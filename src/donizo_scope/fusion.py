"""Cross-modal fusion into ScopeBrief."""

from __future__ import annotations

from donizo_scope.constants import DEFAULT_TVA_RENOVATION_RATE, FUSION_ENGINE_ID
from donizo_scope.provenance import ConflictRecord, Evidence, GapSeverity, ModalitySource, Provenance
from donizo_scope.schema import (
    Assumption,
    ClarifyingQuestion,
    DrainageSpec,
    Exclusion,
    ExtractionMetadata,
    JobCategory,
    MaterialEstimate,
    Measurement,
    PartitionWallSpec,
    RegulatoryContext,
    ScopeBrief,
    ShowerSpec,
    SiteContext,
    SpaceState,
    Task,
    TaskType,
    TextObservation,
    VisionObservation,
    WaterHeaterSpec,
    DrawingObservation,
    AudioObservation,
)
from donizo_scope.fusion_utils import (
    attach_versioned_fields,
    build_material_catalog,
    materials_for_task,
    rank_clarifying_questions,
)
from donizo_scope.provenance import Provenance as Prov


def _q_id(prefix: str, idx: int) -> str:
    return f"{prefix}_{idx:03d}"


def _record_cross_provider_vision_conflicts(
    vision: list[VisionObservation],
    conflicts: list[ConflictRecord],
) -> None:
    """When multiple providers analyze the same photo, preserve drain_visible disagreements."""
    from collections import defaultdict

    by_photo: dict[str, list[VisionObservation]] = defaultdict(list)
    for v in vision:
        by_photo[v.photo_id].append(v)

    for photo_id, obs_list in by_photo.items():
        if len(obs_list) < 2:
            continue
        labeled = [o for o in obs_list if o.drain_visible is not None]
        if len(labeled) < 2:
            continue
        values = {o.drain_visible for o in labeled}
        if len(values) <= 1:
            continue
        conflicts.append(
            ConflictRecord(
                field_path=f"drainage.visibility.{photo_id}",
                values=[str(v) for v in sorted(values, key=lambda x: str(x))],
                evidences=[
                    Evidence(
                        field_path=f"drainage.visibility.{photo_id}",
                        value=o.drain_visible,
                        provenance=o.provenance,
                    )
                    for o in labeled
                ],
                pricing_impact="medium",
                resolution_notes="Vision providers disagree on drain visibility for the same photo.",
            )
        )


def _vision_drain_visibility_blocks(vision: list[VisionObservation]) -> bool:
    """
    Block pricing on photo-only 'no drain visible' only when no photo shows a drain
    and at least one photo explicitly reports drain_visible=False (multi-photo quorum).
    """
    if not vision:
        return False
    if any(v.drain_visible is True for v in vision):
        return False
    return any(v.drain_visible is False for v in vision)


def _is_commercial_venue(site: SiteContext | None) -> bool:
    if not site or not site.venue_type:
        return False
    label = site.venue_type.lower()
    return any(k in label for k in ("bar", "restaurant", "commerce", "professionnel"))


def fuse_observations(
    text: TextObservation | None = None,
    drawing: DrawingObservation | None = None,
    vision: list[VisionObservation] | None = None,
    audio: AudioObservation | None = None,
) -> ScopeBrief:
    """Merge modalities; preserve conflicts; conservative resolution."""
    vision = vision or []
    conflicts: list[ConflictRecord] = []
    evidences: list[Evidence] = []
    modalities: list[str] = []
    extractors: list[str] = []

    if text:
        modalities.append("text")
        extractors.append(text.provenance.extractor_id)
    if drawing:
        modalities.append("drawing")
        extractors.extend([drawing.pass_one.provenance.extractor_id, drawing.pass_two.provenance.extractor_id])
    if vision:
        modalities.append("photo")
        extractors.extend(v.provenance.extractor_id for v in vision)
    if audio:
        modalities.append("audio")
        extractors.append(audio.provenance.extractor_id)
        if audio.text_observation and not text:
            text = audio.text_observation

    # Shower spec — text wins over inference
    shower_count = text.shower_count if text else None
    job_label = text.job_type_label if text else None
    shower_prov = text.provenance if text else Prov(
        modality=ModalitySource.INFERENCE,
        capture_id="fusion",
        extractor_id=FUSION_ENGINE_ID,
        confidence=0.3,
    )

    shower_spec = ShowerSpec(
        shower_count=shower_count,
        job_type_label=job_label,
        operational_target="two operational staff showers" if shower_count == 2 else None,
        provenance=shower_prov,
        confidence=shower_prov.confidence,
    )

    partition = PartitionWallSpec(
        material=text.partition_material if text else None,
        height_m=text.partition_height_m if text else None,
        full_height=text.partition_full_height if text else None,
        provenance=text.provenance if text else None,
        confidence=text.provenance.confidence if text else 0.4,
    )

    if drawing and text and text.partition_height_m:
        for dim in drawing.pass_one.dimensions:
            if dim.get("label") == "partition_wall_height_m":
                dval = dim.get("value")
                if dval and abs(float(dval) - float(text.partition_height_m)) > 0.15:
                    conflicts.append(
                        ConflictRecord(
                            field_path="partition_wall.height_m",
                            values=[text.partition_height_m, dval],
                            evidences=[
                                Evidence(
                                    field_path="partition_wall.height_m",
                                    value=text.partition_height_m,
                                    provenance=text.provenance,
                                ),
                                Evidence(
                                    field_path="partition_wall.height_m",
                                    value=dval,
                                    provenance=drawing.pass_one.provenance,
                                ),
                            ],
                            pricing_impact="medium",
                            resolution_notes="Text customer spec retained; drawing dimension flagged.",
                        )
                    )
                    evidences.extend(conflicts[-1].evidences)

    drainage = DrainageSpec(
        drain_diameter_mm=text.drain_diameter_mm if text else None,
        wall_opening_required=text.wall_opening_required if text else None,
        evacuation_location_known=False,
        provenance=text.provenance if text else None,
        confidence=text.provenance.confidence if text else 0.4,
    )

    if drawing and drawing.pass_two.drain_location_hypothesis:
        drainage.evacuation_location_known = False  # still unknown exact point

    water_heater = WaterHeaterSpec(
        installation_required=text.water_heater_install if text else None,
        connection_required=text.water_heater_connect if text else None,
        provenance=text.provenance if text else None,
        confidence=text.provenance.confidence if text else 0.4,
    )

    # Vision vs text/drawing on drain visibility
    clarifying: list[ClarifyingQuestion] = []
    q_idx = 0

    if text:
        for q in text.clarifying_questions:
            clarifying.append(
                ClarifyingQuestion(
                    question_id=_q_id("text", q_idx),
                    question=q,
                    severity=GapSeverity.MUST_HAVE
                    if "drainage" in q.lower() or "évacuation" in q.lower() or "evacuation" in q.lower()
                    else GapSeverity.NICE_TO_HAVE,
                    related_field_paths=["drainage.evacuation_location"],
                    provenance=text.provenance,
                    blocks_pricing="drainage" in q.lower() or "évacuation" in q.lower(),
                )
            )
            q_idx += 1

    site = SiteContext(
        location_description="Paris wine bar — back utility area",
        venue_type="wine bar / restaurant",
        city="Paris",
        area_description="rear utility / vestiaire zone",
        provenance=text.provenance if text else shower_prov,
    )

    if _vision_drain_visibility_blocks(vision):
        for v in vision:
            if v.drain_visible is False:
                clarifying.append(
                    ClarifyingQuestion(
                        question_id=_q_id("vision", q_idx),
                        question=f"Photo {v.photo_id}: no visible floor drain — confirm evacuation path and access.",
                        severity=GapSeverity.MUST_HAVE,
                        related_field_paths=["drainage.evacuation_location"],
                        provenance=v.provenance,
                        blocks_pricing=True,
                        pricing_impact="high",
                    )
                )
                q_idx += 1
        if drawing:
            false_photo = next(v for v in vision if v.drain_visible is False)
            conflicts.append(
                ConflictRecord(
                    field_path="drainage.visibility",
                    values=["drawing_hypothesis", "photo_not_visible"],
                    evidences=[
                        Evidence(
                            field_path="drainage.visibility",
                            value=drawing.pass_two.drain_location_hypothesis,
                            provenance=drawing.pass_two.provenance,
                        ),
                        Evidence(
                            field_path="drainage.visibility",
                            value=False,
                            provenance=false_photo.provenance,
                        ),
                    ],
                    pricing_impact="high",
                    resolution_notes="Drawing suggests drain; photo does not confirm — site visit required.",
                )
            )

    _record_cross_provider_vision_conflicts(vision, conflicts)

    if drainage and not drainage.evacuation_location_known:
        clarifying.append(
            ClarifyingQuestion(
                question_id=_q_id("fusion", q_idx),
                question="Confirm exact Ø100 evacuation tie-in location and wall opening path (site visit or photos).",
                severity=GapSeverity.MUST_HAVE,
                related_field_paths=["drainage.evacuation_location"],
                provenance=drainage.provenance or shower_prov,
                blocks_pricing=True,
                pricing_impact="high",
            )
        )
        q_idx += 1

    if drawing:
        for q in drawing.pass_two.questions:
            clarifying.append(
                ClarifyingQuestion(
                    question_id=_q_id("draw", q_idx),
                    question=q,
                    severity=GapSeverity.NICE_TO_HAVE,
                    related_field_paths=["measurements"],
                    provenance=drawing.pass_two.provenance,
                )
            )
            q_idx += 1

    clarifying.append(
        ClarifyingQuestion(
            question_id=_q_id("ignore", q_idx),
            question="Confirm preferred finish/paint color for exposed placo face if not already specified.",
            severity=GapSeverity.IGNORE,
            related_field_paths=["partition_wall.material"],
            provenance=shower_prov,
            blocks_pricing=False,
            pricing_impact="low",
        )
    )
    q_idx += 1

    clarifying = rank_clarifying_questions(clarifying)

    # Existing / target state
    existing_obs = ["back utility area of Paris wine bar — pre-renovation"]
    if vision:
        for v in vision:
            existing_obs.extend(v.observations[:3])
    existing_obs_flat = list(existing_obs)

    existing_prov = vision[0].provenance if vision else (text.provenance if text else shower_prov)
    existing_state = SpaceState(
        description="Existing utility/back-bar area with stone/plaster walls; no staff showers installed.",
        observations=existing_obs_flat[:8],
        provenance=existing_prov,
        confidence=0.65 if vision else 0.55,
    )

    target_state = SpaceState(
        description=(
            "Two staff changing-room showers with 2m partial-height placo partition, "
            "water heater installed and connected, drainage tied to existing Ø100 evacuation."
        ),
        observations=["two operational showers", "partition not full height"],
        provenance=shower_prov,
        confidence=shower_prov.confidence,
    )

    material_catalog = build_material_catalog(
        shower_prov, partition.material if partition else None
    )
    materials: list[MaterialEstimate] = list(material_catalog.values())

    measurements: list[Measurement] = []
    if drawing:
        for i, dim in enumerate(drawing.pass_one.dimensions):
            if "value" in dim:
                measurements.append(
                    Measurement(
                        measurement_id=f"draw_dim_{i}",
                        label=str(dim.get("label", "dimension")),
                        value=float(dim["value"]),
                        unit=str(dim.get("unit", "m")),
                        provenance=drawing.pass_one.provenance,
                        confidence=float(dim.get("confidence", 0.55)),
                    )
                )

    assumptions: list[Assumption] = []
    if text:
        for i, a in enumerate(text.assumptions):
            assumptions.append(
                Assumption(
                    assumption_id=f"asm_{i}",
                    description=a,
                    provenance=text.provenance,
                    confidence=0.8,
                )
            )

    exclusions: list[Exclusion] = []
    if text:
        for i, e in enumerate(text.exclusions):
            exclusions.append(
                Exclusion(
                    exclusion_id=f"exc_{i}",
                    description=e,
                    provenance=text.provenance,
                )
            )

    commercial_venue = _is_commercial_venue(site)
    regulatory = RegulatoryContext(
        tva_category_rate=None if commercial_venue else DEFAULT_TVA_RENOVATION_RATE,
        tva_category_label="TVA rénovation 10% (à confirmer — locaux professionnels)"
        if not commercial_venue
        else "TVA à confirmer — locaux professionnels (wine bar)",
        tva_uncertain=True,
        permits_required=[],
        provenance=Prov(
            modality=ModalitySource.INFERENCE,
            capture_id="fusion",
            extractor_id=FUSION_ENGINE_ID,
            confidence=0.45,
            notes="commercial premises — rate not confirmed from customer input",
        ),
        confidence=0.45,
    )

    tasks = _build_tasks(
        text, shower_spec, partition, drainage, water_heater, material_catalog
    )

    brief = ScopeBrief(
        title="Création de 2 douches vestiaires — wine bar Paris",
        description=text and " ".join(
            filter(None, [job_label, f"{shower_count} showers" if shower_count else ""])
        )
        or "Staff shower installation",
        job_category=JobCategory.INTERIOR_WET_ROOM,
        site=site,
        existing_state=existing_state,
        target_state=target_state,
        shower_spec=shower_spec,
        partition_wall=partition,
        water_heater=water_heater,
        drainage=drainage,
        tasks=tasks,
        materials=materials,
        measurements=measurements,
        assumptions=assumptions,
        exclusions=exclusions,
        clarifying_questions=clarifying,
        regulatory_context=regulatory,
        extraction_metadata=ExtractionMetadata(
            extractors_used=list(dict.fromkeys(extractors)),
            modalities_present=modalities,
            conflicts=conflicts,
            evidences=evidences,
            fusion_engine_id=FUSION_ENGINE_ID,
        ),
    )
    return attach_versioned_fields(brief, shower_prov)


def _build_tasks(
    text: TextObservation | None,
    shower: ShowerSpec,
    partition: PartitionWallSpec,
    drainage: DrainageSpec,
    water_heater: WaterHeaterSpec,
    catalog: dict[str, MaterialEstimate],
) -> list[Task]:
    prov = text.provenance if text else Prov(
        modality=ModalitySource.INFERENCE,
        capture_id="fusion",
        extractor_id=FUSION_ENGINE_ID,
        confidence=0.5,
    )
    tasks: list[Task] = []

    if partition.material or partition.height_m:
        tasks.append(
            Task(
                task_id="task_partition",
                task_type=TaskType.PARTITION_WALL,
                description=f"Build partial-height partition ({partition.material or 'placo'}, {partition.height_m or '?'}m)",
                point_a_initial_state="Open utility volume",
                point_b_final_state=f"Partition ~{partition.height_m}m, not full height",
                materials=materials_for_task("task_partition", catalog),
                provenance=prov,
                confidence=prov.confidence,
                dependencies=[],
                pricing_impact="high",
            )
        )

    if drainage.wall_opening_required:
        tasks.append(
            Task(
                task_id="task_wall_opening",
                task_type=TaskType.WALL_OPENING,
                description="Open wall to access existing Ø100 evacuation",
                point_a_initial_state="Closed wall",
                point_b_final_state="Opening with access to evacuation stack",
                materials=materials_for_task("task_wall_opening", catalog),
                provenance=prov,
                confidence=prov.confidence,
                dependencies=["task_partition"],
                pricing_impact="high",
            )
        )

    if drainage.drain_diameter_mm:
        tasks.append(
            Task(
                task_id="task_drain",
                task_type=TaskType.PLUMBING_DRAIN,
                description=f"Plumbing drainage connection to Ø{drainage.drain_diameter_mm} evacuation",
                point_a_initial_state="No shower drainage",
                point_b_final_state="Showers drained to existing evacuation",
                materials=materials_for_task("task_drain", catalog),
                provenance=prov,
                confidence=0.7,
                dependencies=["task_wall_opening"],
                pricing_impact="high",
            )
        )

    if water_heater.installation_required:
        tasks.append(
            Task(
                task_id="task_wh_install",
                task_type=TaskType.WATER_HEATER,
                description="Install water heater",
                point_a_initial_state="No dedicated water heater for showers",
                point_b_final_state="Water heater installed",
                materials=materials_for_task("task_wh_install", catalog),
                provenance=prov,
                confidence=prov.confidence,
                dependencies=[],
                pricing_impact="medium",
            )
        )

    if water_heater.connection_required:
        tasks.append(
            Task(
                task_id="task_wh_connect",
                task_type=TaskType.WATER_HEATER,
                description="Connect water heater (plumbing + electrical)",
                point_a_initial_state="Water heater not connected",
                point_b_final_state="Operational hot water supply for showers",
                materials=materials_for_task("task_wh_connect", catalog),
                provenance=prov,
                confidence=prov.confidence,
                dependencies=["task_wh_install"],
                pricing_impact="medium",
            )
        )

    if shower.shower_count:
        tasks.append(
            Task(
                task_id="task_showers",
                task_type=TaskType.SHOWER_INSTALL,
                description=f"Install {shower.shower_count} staff showers",
                point_a_initial_state="No showers",
                point_b_final_state=shower.operational_target or f"{shower.shower_count} operational showers",
                materials=materials_for_task("task_showers", catalog),
                provenance=prov,
                confidence=prov.confidence,
                dependencies=["task_partition", "task_drain"],
                pricing_impact="high",
            )
        )

    return tasks
