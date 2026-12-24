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