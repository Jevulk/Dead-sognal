# CURRENT SCOPE — 24 and 48 square miles only
User approved evaluation of these two candidate footprints, not final dimensions. Retain all prior gameplay, technical, terrain, originality and benchmark criteria. Older 108/192/1200 scenarios below are historical sensitivity references only.

## Actual atlas v1.28 comparison
Read complete atlas HTML from library file_0000000023e4822f8439b712c6db5352 and compared with repository master supplement and CANON_RECOVERY_M10_M13.md / CANON_RECOVERY_M14_M18.md. Atlas has 24 rows numbered by array index, local/regional switch hardcoded at index 11. M12 A Trail Gone Cold missing as distinct entry; M11 historical betrayal needs evidence recovery; atlas rows 11–17 correspond to later M13–19; M15 old flood scenario superseded by three-civilian rescue; M17 missing bridge and return; M18 wrong origin and route; dam obsolete label. M19 remains provisional. Do not mechanically renumber all rows or assume later mission approvals. Preserve existing pins and appearance; reconcile authoritative mission inventory before updating both atlas and player map. Master supplement itself has older chapter chronology requiring supersession audit. Full reconciliation remains open.

# VALIDATION HOLD — master-to-atlas reconciliation required
User directed that the atlas mission routes must first be reconciled against the current master and approved amendments. All numerical results below are exploratory only; withdraw the provisional 48 mi² recommendation as a decision basis until rerun. Preserve approved geographic locations. Recover every mission's start, intermediate stops, end, chronology, transport mode, story gates and transitions from authoritative approved sources; reconcile atlas and Jack's map together; verify route completeness and continuity independently; then rerun all scale scenarios and publish evidence. Do not treat old atlas mission rows as authoritative. Escalate genuine conflicts immediately. No spending.

# Ashford Valley spatial design work package
Status: provisional analytical recommendation; no approved geographic changes.
Preserve approved geography, all locations, 18 communities, campaign chronology, discovery restrictions, persistent infrastructure and faction logistics. Reference games are benchmarks only, not templates. No spending. Independently validate before and after commits; CI is secondary assurance.

## Model
Existing atlas v1.28 regional schematic coordinates, canvas 1100 x 600. Scenario assumes uniform conversion sqrt(area/660000) miles per unit and illustrative road detour factor 1.3; 30 mph vehicle, 3 mph walking. Canvas includes margins and is not surveyed terrain. Results are sensitivity estimates, not actual game measurements. Preserve realistic local building and encounter dimensions. M19 route provisional pending exact mission verification. M17 return via Interchange is a modeled assumption.

## Coordinates (unchanged)
{
  "Home": [
    150,
    486
  ],
  "Rail": [
    430,
    437
  ],
  "Forest": [
    153,
    292
  ],
  "Interchange": [
    305,
    363
  ],
  "Cedar": [
    114,
    399
  ],
  "Dam": [
    551,
    239
  ],
  "Spill": [
    442,
    319
  ],
  "Fort": [
    766,
    298
  ],
  "Ash": [
    802,
    476
  ],
  "Helix": [
    927,
    175
  ],
  "Relay": [
    743,
    98
  ],
  "Zero": [
    564,
    49
  ],
  "Pine": [
    186,
    142
  ],
  "Quarry": [
    394,
    97
  ],
  "Mill": [
    968,
    272
  ]
}

## Route sensitivity
[
  {
    "mission": "M17",
    "route": [
      "Fort",
      "Rail",
      "Interchange",
      "Forest",
      "Interchange",
      "Rail"
    ],
    "units": 990,
    "scenarios": [
      {
        "area": 24,
        "miles": 7.8,
        "driveMin": 16,
        "walkMin": 155
      },
      {
        "area": 48,
        "miles": 11,
        "driveMin": 22,
        "walkMin": 219
      },
      {
        "area": 108,
        "miles": 16.5,
        "driveMin": 33,
        "walkMin": 329
      },
      {
        "area": 192,
        "miles": 21.9,
        "driveMin": 44,
        "walkMin": 439
      },
      {
        "area": 1200,
        "miles": 54.9,
        "driveMin": 110,
        "walkMin": 1097
      }
    ]
  },
  {
    "mission": "M18",
    "route": [
      "Rail",
      "Interchange",
      "Cedar",
      "Home"
    ],
    "units": 434,
    "scenarios": [
      {
        "area": 24,
        "miles": 3.4,
        "driveMin": 7,
        "walkMin": 68
      },
      {
        "area": 48,
        "miles": 4.8,
        "driveMin": 10,
        "walkMin": 96
      },
      {
        "area": 108,
        "miles": 7.2,
        "driveMin": 14,
        "walkMin": 144
      },
      {
        "area": 192,
        "miles": 9.6,
        "driveMin": 19,
        "walkMin": 192
      },
      {
        "area": 1200,
        "miles": 24,
        "driveMin": 48,
        "walkMin": 481
      }
    ]
  },
  {
    "mission": "M19",
    "route": [
      "Home",
      "Rail",
      "Spill",
      "Dam"
    ],
    "units": 538,
    "scenarios": [
      {
        "area": 24,
        "miles": 4.2,
        "driveMin": 8,
        "walkMin": 84
      },
      {
        "area": 48,
        "miles": 6,
        "driveMin": 12,
        "walkMin": 119
      },
      {
        "area": 108,
        "miles": 8.9,
        "driveMin": 18,
        "walkMin": 179
      },
      {
        "area": 192,
        "miles": 11.9,
        "driveMin": 24,
        "walkMin": 239
      },
      {
        "area": 1200,
        "miles": 29.8,
        "driveMin": 60,
        "walkMin": 597
      }
    ]
  },
  {
    "mission": "M20",
    "route": [
      "Dam",
      "Rail"
    ],
    "units": 232,
    "scenarios": [
      {
        "area": 24,
        "miles": 1.8,
        "driveMin": 4,
        "walkMin": 36
      },
      {
        "area": 48,
        "miles": 2.6,
        "driveMin": 5,
        "walkMin": 51
      },
      {
        "area": 108,
        "miles": 3.9,
        "driveMin": 8,
        "walkMin": 77
      },
      {
        "area": 192,
        "miles": 5.1,
        "driveMin": 10,
        "walkMin": 103
      },
      {
        "area": 1200,
        "miles": 12.9,
        "driveMin": 26,
        "walkMin": 257
      }
    ]
  }
]

## Recommendation
Prototype 48 square miles first, compare 24 and 108; retain 192 and 1200 as stress scenarios. Do not approve final footprint until all mission routes, settlement footprints, road topology, elevation, sightlines, seasonal accessibility, convoy staging, exploration density, streaming performance and actual measured traversal are validated. Target average mandatory travel near 10 minutes per mission, regional vehicle travel 10–15 minutes, major expeditions 15–25 minutes; exceptions justified by meaningful gameplay. Preserve peaceful travel and avoid forced encounters. No arbitrary fast travel or teleportation introduced. Correct stale atlas M17 return and M18 start/route and Hawthorne Dam naming without moving pins. Atlas and player map must share underlying geography, with discovery gating. Remaining work: recover all mission routes and actual terrain/road data, validate local footprint budgets, simulate all missions, independently verify results, synchronize affected artifacts and published Command Center. Escalate genuine design conflicts immediately; routine corrections autonomous.

## Additional user-approved evaluation scope
Preserve the existing map appearance and geographic identity. Recommend terrain, elevation and topography only where justified by master requirements, mission movement, hydrology, sightlines, accessibility or exploration; document rationale and impacts before substantive changes. Explicitly evaluate 108 mi² alongside 24, 48, 192 and original 1200. After authoritative mission reconciliation, measure quarter/half/full map crossings separately for mandatory within-mission legs, between-mission transitions, cumulative mission route length, uninterrupted player-controlled travel and optional exploration. Separate cinematic transitions from actual player travel; distinguish distance traveled from geographic displacement. Use calibrated map span and road topology, not schematic canvas alone. Report counts and percentages, travel mode, seasonal effects, longest uninterrupted leg, and distribution across campaign sessions. A long optional crossing is not a pacing defect. No final scale approval inferred.

Illustrative equivalent-square crossing times (minutes; walk 3 mph, run 7 mph, convoy/road average 30 mph, clear road 45 mph; no obstacles):
[
  {
    "area": 48,
    "span": 6.928203230275509,
    "crossings": [
      {
        "fraction": 0.25,
        "minutes": [
          35,
          15,
          3,
          2
        ]
      },
      {
        "fraction": 0.5,
        "minutes": [
          69,
          30,
          7,
          5
        ]
      },
      {
        "fraction": 1,
        "minutes": [
          139,
          59,
          14,
          9
        ]
      }
    ]
  },
  {
    "area": 108,
    "span": 10.392304845413264,
    "crossings": [
      {
        "fraction": 0.25,
        "minutes": [
          52,
          22,
          5,
          3
        ]
      },
      {
        "fraction": 0.5,
        "minutes": [
          104,
          45,
          10,
          7
        ]
      },
      {
        "fraction": 1,
        "minutes": [
          208,
          89,
          21,
          14
        ]
      }
    ]
  },
  {
    "area": 192,
    "span": 13.856406460551018,
    "crossings": [
      {
        "fraction": 0.25,
        "minutes": [
          69,
          30,
          7,
          5
        ]
      },
      {
        "fraction": 0.5,
        "minutes": [
          139,
          59,
          14,
          9
        ]
      },
      {
        "fraction": 1,
        "minutes": [
          277,
          119,
          28,
          18
        ]
      }
    ]
  }
]
## Latest user approval — 2026-12-26
Retain 24, 48 and 108 square miles as active candidates, superseding earlier two-candidate scope restriction; no final scale approved. Preserve regional appearance and relationships; develop realistic local dimensions in parallel, without fixing unvalidated regional transforms. Build coordinate-based Brookhaven aerial map with buildings, streets, parcels, parks, hospital and parking, continuous zoom, shared player geography and separate discovery visibility. Reconcile campaign routes before final scale decision. Verdansk benchmark approximately 9 km² (3.47 mi²), Activision 2021 filing describes more than 9 km²; https://s3.amazonaws.com/data.warlight.net/other/ActivisionVsWarzoneLawsuit.pdf . Benchmark only, not target. Existing validation hold remains. No geometry or implementation changed.

## SUPERSEDING SCALE DECISION — 2026-12-26 16:31 Central
User explicitly eliminates 108 square miles due to excessive travel and development expense. Only 24 and 48 square miles remain active candidates; 108, 192 and 1200 historical references only, excluded from active design and simulation scope. No final footprint approved. Preserve existing regional appearance, realistic local dimensions, shared atlas/player map, mission reconciliation gate and no spending. Proceed with Brookhaven coordinate-based local design independently of final regional transform. Prefer dense meaningful environments over unnecessary land area. No geometry or implementation changed by this decision.

## Current atlas visual authority — user confirmed 2026-12-26
User screenshot IMG_0303.jpeg of current interactive atlas supersedes older local schematic placement for Brookhaven. Preserve artwork, rail alignment, waterways, roads, terrain and existing marker positions. Mercer house east of Brookhaven stop, northwest of dispatch depot; Interchange northeast; distant tower northwest. Unlabeled markers remain unidentified. Screenshot is not surveyed geometry; do not infer exact scale or hospital position. Prior Brookhaven grid prototype is not approved geography. Recover current atlas source and coordinate transforms before placement; atlas and player map update together. Active scale candidates 24 and 48 mi² only.

## Superseding atlas deliverable decision — 2026-12-26
User directs updating existing atlas instead of creating separate Brookhaven aerial map. Existing atlas is sole geographic design deliverable; standalone prototype retired as geographic authority. Integrate all required Brookhaven detail (terrain, elevation, roads, parcels, buildings, parks, residence, hospital campus, parking, entrances, floor plans, rail, waterways, mission routes and objects) into existing atlas with continuous zoom, realistic local dimensions and shared player map geography. Preserve current screenshot artwork and landmarks; recover actual current atlas source before edits. 24/48 mi² only. No claim of completed atlas update or geometry validation.
