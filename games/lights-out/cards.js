window.CARDS = {
  "version": "0.6",
  "teams": {
    "McLaren": {
      "frame": "#ff8000",
      "bg": "#fff1e3"
    },
    "Ferrari": {
      "frame": "#c8102e",
      "bg": "#fdeceb"
    },
    "Mercedes": {
      "frame": "#00857c",
      "bg": "#e2f5f3"
    },
    "Alpine": {
      "frame": "#0072ce",
      "bg": "#fdeaf4"
    }
  },
  "drivers": [
    {
      "id": "norris",
      "name": "Lando Norris",
      "num": "4",
      "team": "McLaren",
      "flag": "🇬🇧",
      "ability": {
        "id": "pole_sitter",
        "name": "Pole Sitter",
        "text": "In qualifying, roll 2 dice and keep the higher one."
      },
      "moves": [
        {
          "id": "purple_sector",
          "name": "Purple Sector",
          "cost": 2,
          "kind": "pull",
          "amount": 2,
          "text": "Then draw a Pit Wall card."
        },
        {
          "id": "late_lunge",
          "name": "Late Lunge",
          "cost": 3,
          "kind": "overtake",
          "text": "Then roll. On a 1 you lock up: take 2 wear counters."
        }
      ],
      "strong": "FAST",
      "weak": "WET"
    },
    {
      "id": "piastri",
      "name": "Oscar Piastri",
      "num": "81",
      "team": "McLaren",
      "flag": "🇦🇺",
      "ability": {
        "id": "ice_cold",
        "name": "Ice Cold",
        "text": "When a Mistake card makes you roll, roll 2 dice and keep the higher one."
      },
      "moves": [
        {
          "id": "undercut",
          "name": "Undercut",
          "cost": 2,
          "kind": "pull",
          "amount": 3,
          "text": "Only on a turn you pitted."
        },
        {
          "id": "switchback",
          "name": "Switchback",
          "cost": 3,
          "kind": "overtake",
          "text": "Fake one way, pass the other."
        }
      ],
      "strong": "STREET",
      "weak": "WET"
    },
    {
      "id": "hamilton",
      "name": "Lewis Hamilton",
      "num": "44",
      "team": "Ferrari",
      "flag": "🇬🇧",
      "ability": {
        "id": "seven_time_champion",
        "name": "Seven-Time Champion",
        "text": "Start the race with 4 Pit Wall cards, not 3."
      },
      "moves": [
        {
          "id": "hammer_time",
          "name": "Hammer Time",
          "cost": 3,
          "kind": "pull",
          "amount": 3,
          "text": "Then remove 1 wear counter."
        },
        {
          "id": "late_braker",
          "name": "Late Braker",
          "cost": 3,
          "kind": "overtake",
          "text": "Defend costs 1⚡ more against this."
        }
      ],
      "strong": "NIGHT",
      "weak": "none"
    },
    {
      "id": "leclerc",
      "name": "Charles Leclerc",
      "num": "16",
      "team": "Ferrari",
      "flag": "🇲🇨",
      "ability": {
        "id": "front_row_flyer",
        "name": "Front Row Flyer",
        "text": "If you win qualifying, start with the token on your 2, not your 1."
      },
      "moves": [
        {
          "id": "flat_out",
          "name": "Flat Out",
          "cost": 2,
          "kind": "pull",
          "amount": 3,
          "text": "Then take 1 wear counter."
        },
        {
          "id": "send_it",
          "name": "Send It",
          "cost": 2,
          "kind": "overtake",
          "text": "You pass first, then roll. On a 1 you spin: move the token 3 toward your opponent."
        }
      ],
      "strong": "STREET",
      "weak": "WET"
    },
    {
      "id": "russell",
      "name": "George Russell",
      "num": "63",
      "team": "Mercedes",
      "flag": "🇬🇧",
      "ability": {
        "id": "smooth_hands",
        "name": "Smooth Hands",
        "text": "Your tires last 1 extra wear counter."
      },
      "moves": [
        {
          "id": "one_stop_hero",
          "name": "One-Stop Hero",
          "cost": 2,
          "kind": "pull",
          "amount": 2,
          "text": "Pull 3 if you have 4 or more wear counters."
        },
        {
          "id": "clean_pass",
          "name": "Clean Pass",
          "cost": 3,
          "kind": "overtake",
          "text": "Then remove 1 wear counter."
        }
      ],
      "strong": "DAY",
      "weak": "WET"
    },
    {
      "id": "antonelli",
      "name": "Kimi Antonelli",
      "num": "12",
      "team": "Mercedes",
      "flag": "🇮🇹",
      "ability": {
        "id": "energy_saver",
        "name": "Energy Saver",
        "text": "Start every race with 1 extra ⚡ (that's 2⚡, or 3⚡ on NIGHT tracks)."
      },
      "moves": [
        {
          "id": "full_send",
          "name": "Full Send",
          "cost": 2,
          "kind": "pull",
          "amount": 3,
          "text": "Then roll. On a 1, track limits: move the token 2 toward your opponent."
        },
        {
          "id": "from_the_back",
          "name": "From the Back",
          "cost": 3,
          "kind": "overtake",
          "text": "Reaches 1 space past the Overtake Range. Always take 2 wear counters after."
        }
      ],
      "strong": "NIGHT",
      "weak": "WET"
    },
    {
      "id": "gasly",
      "name": "Pierre Gasly",
      "num": "10",
      "team": "Alpine",
      "flag": "🇫🇷",
      "ability": {
        "id": "door_closed",
        "name": "Door's Closed",
        "text": "When you Defend, draw 1 Pit Wall card."
      },
      "moves": [
        {
          "id": "clean_air",
          "name": "Clean Air",
          "cost": 2,
          "kind": "pull",
          "amount": 2,
          "text": "Pull 3 if you're leading."
        },
        {
          "id": "slingshot",
          "name": "Slingshot",
          "cost": 3,
          "kind": "overtake",
          "text": "Tuck into the tow, then fly past."
        }
      ],
      "strong": "FAST",
      "weak": "none"
    },
    {
      "id": "colapinto",
      "name": "Franco Colapinto",
      "num": "43",
      "team": "Alpine",
      "flag": "🇦🇷",
      "ability": {
        "id": "chaos_agent",
        "name": "Chaos Agent",
        "text": "When a Virtual Safety Car or Red Flag flips, draw 1 Pit Wall card."
      },
      "moves": [
        {
          "id": "raw_pace",
          "name": "Raw Pace",
          "cost": 2,
          "kind": "pull",
          "amount": 2,
          "text": "Roll first. On a 5 or 6, Pull 3."
        },
        {
          "id": "elbows_out",
          "name": "Elbows Out",
          "cost": 3,
          "kind": "overtake",
          "text": "Your opponent takes 1 wear counter."
        }
      ],
      "strong": "STREET",
      "weak": "WET"
    }
  ],
  "tracks": [
    {
      "id": "silverstone",
      "name": "Silverstone",
      "gp": "British Grand Prix",
      "flag": "🇬🇧",
      "chips": [
        "FAST",
        "DAY"
      ],
      "laps": 8,
      "pit": 4,
      "range": 3,
      "rule": "<b>British weather:</b> shuffle the extra Rain! card into Race Control.",
      "flavor": "Flat out through Maggotts and Becketts. Bring a raincoat."
    },
    {
      "id": "melbourne",
      "name": "Melbourne",
      "gp": "Australian Grand Prix",
      "flag": "🇦🇺",
      "chips": [
        "STREET",
        "DAY"
      ],
      "laps": 8,
      "pit": 3,
      "range": 2,
      "rule": "<b>Walls everywhere:</b> shuffle the extra Safety Car card into Race Control.",
      "flavor": "Albert Park, around the lake. The season starts here."
    },
    {
      "id": "lusail",
      "name": "Lusail",
      "gp": "Qatar Grand Prix",
      "flag": "🇶🇦",
      "chips": [
        "FAST",
        "NIGHT"
      ],
      "laps": 8,
      "pit": 4,
      "range": 3,
      "rule": "<b>Kerbs that bite:</b> shuffle the extra Track Limits card into Race Control.",
      "flavor": "Under the floodlights in the desert. Run wide and the stewards will see it."
    },
    {
      "id": "las_vegas",
      "name": "Las Vegas",
      "gp": "Las Vegas Grand Prix",
      "flag": "🇺🇸",
      "chips": [
        "STREET",
        "NIGHT"
      ],
      "laps": 8,
      "pit": 3,
      "range": 3,
      "rule": "<b>The Strip:</b> shuffle the extra Slipstream card into Race Control.",
      "flavor": "Midnight on the Strip, flat out past the casinos."
    }
  ],
  "tires": [
    {
      "id": "soft",
      "name": "Soft",
      "color": "#d62828",
      "bg": "#fdeaea",
      "life": 3,
      "text": "<b>Fast!</b> Boost pulls 2. Wears out quick."
    },
    {
      "id": "medium",
      "name": "Medium",
      "color": "#f2c200",
      "bg": "#fff8dc",
      "life": 5,
      "text": "The all-rounder. No bonus, no worries."
    },
    {
      "id": "hard",
      "name": "Hard",
      "color": "#9a9a9a",
      "bg": "#f4f4f4",
      "life": 7,
      "text": "Lasts almost the whole race."
    },
    {
      "id": "inter",
      "name": "Intermediate",
      "color": "#2a9d3f",
      "bg": "#e8f6eb",
      "life": 5,
      "text": "For the rain. WET track: Boost pulls 2. DRY track: take 2 wear counters a turn."
    }
  ],
  "raceControl": [
    {
      "id": "green_flag",
      "n": 3,
      "flag": "🟢",
      "name": "Green Flag",
      "text": "Clean racing. Nothing happens this lap."
    },
    {
      "id": "safety_car",
      "n": 1,
      "flag": "🚨",
      "name": "Safety Car",
      "text": "Bunch up! Lead bigger than 3? Move the token to the leader's 3. Pit stops cost only 1 this lap."
    },
    {
      "id": "safety_car",
      "n": 1,
      "flag": "🚨",
      "name": "Safety Car",
      "text": "Bunch up! Lead bigger than 3? Move the token to the leader's 3. Pit stops cost only 1 this lap.",
      "extra": "Melbourne"
    },
    {
      "id": "vsc",
      "n": 1,
      "flag": "🟨",
      "name": "Virtual Safety Car",
      "text": "Everyone slows down. No Pulls or Overtakes this lap (you can still pit, charge and play other cards). Pit stops cost 2 less."
    },
    {
      "id": "rain",
      "n": 1,
      "flag": "🌧️",
      "name": "Rain!",
      "text": "The track is WET until Sun's Out flips. Dry tires take 2 wear counters a turn. Time for Inters?"
    },
    {
      "id": "rain",
      "n": 1,
      "flag": "🌧️",
      "name": "Rain!",
      "text": "The track is WET until Sun's Out flips. Dry tires take 2 wear counters a turn. Time for Inters?",
      "extra": "Silverstone"
    },
    {
      "id": "suns_out",
      "n": 1,
      "flag": "☀️",
      "name": "Sun's Out",
      "text": "The track is DRY again. Inters take 2 wear counters a turn. Already dry? Nothing happens."
    },
    {
      "id": "yellow_flag",
      "n": 1,
      "flag": "🟡",
      "name": "Yellow Flag",
      "text": "Waved yellows. No Overtakes this lap."
    },
    {
      "id": "backmarkers",
      "n": 1,
      "flag": "🔵",
      "name": "Backmarkers",
      "text": "Traffic ahead! The leader's Pulls are 1 less this lap."
    },
    {
      "id": "slipstream",
      "n": 1,
      "flag": "💨",
      "name": "Slipstream",
      "text": "The chaser tucks into the tow: +1⚡."
    },
    {
      "id": "slipstream",
      "n": 1,
      "flag": "💨",
      "name": "Slipstream",
      "text": "The chaser tucks into the tow: +1⚡.",
      "extra": "Las Vegas"
    },
    {
      "id": "lock_up",
      "n": 1,
      "flag": "💥",
      "name": "Lock-Up",
      "text": "Both drivers roll. On a 1 or 2 you lock up: take 1 wear counter and move the token 1 toward your opponent.",
      "mistake": true
    },
    {
      "id": "track_limits",
      "n": 1,
      "flag": "⚠️",
      "name": "Track Limits",
      "text": "Both drivers roll. On a 1, 5-second penalty: move the token 2 toward your opponent.",
      "mistake": true
    },
    {
      "id": "track_limits",
      "n": 1,
      "flag": "⚠️",
      "name": "Track Limits",
      "text": "Both drivers roll. On a 1, 5-second penalty: move the token 2 toward your opponent.",
      "mistake": true,
      "extra": "Lusail"
    },
    {
      "id": "debris",
      "n": 1,
      "flag": "🛞",
      "name": "Debris",
      "text": "Both drivers roll. On a 1, puncture! You must pit on your turn this lap."
    },
    {
      "id": "red_flag",
      "n": 1,
      "flag": "🟥",
      "name": "Red Flag",
      "text": "Race stopped! Both drivers fit any tire for free and clear all wear. Lead bigger than 3? Move the token to the leader's 3."
    }
  ],
  "pitWall": [
    {
      "id": "defend",
      "n": 3,
      "name": "Defend",
      "when": "Opponent's turn",
      "text": "When your opponent says \"Overtake!\", pay 2⚡: their Overtake fails. They get their ⚡ back."
    },
    {
      "id": "fast_pit_stop",
      "n": 2,
      "name": "Fast Pit Stop",
      "when": "When you pit",
      "text": "A 1.9-second stop! Your pit stop costs 2 less. One per stop. Not during a Safety Car or VSC."
    },
    {
      "id": "overtake_mode",
      "n": 2,
      "name": "Overtake Mode",
      "when": "Your turn",
      "text": "Chasing and inside the Overtake Range? +2⚡ (max 4)."
    },
    {
      "id": "fastest_lap",
      "n": 2,
      "name": "Fastest Lap",
      "when": "Your turn",
      "text": "Pull 2. Take 1 wear counter."
    },
    {
      "id": "tire_management",
      "n": 2,
      "name": "Tire Management",
      "when": "Your turn",
      "text": "Remove 2 wear counters."
    },
    {
      "id": "lift_and_coast",
      "n": 2,
      "name": "Lift and Coast",
      "when": "Your turn",
      "text": "+2⚡ (max 4) and remove 1 wear counter. <b>You can't use a move this turn.</b>"
    },
    {
      "id": "race_engineer",
      "n": 2,
      "name": "Race Engineer",
      "when": "Your turn",
      "text": "Draw 2 Pit Wall cards."
    },
    {
      "id": "strategy_call",
      "n": 1,
      "name": "Strategy Call",
      "when": "Your turn",
      "text": "Look at the top 3 Race Control cards. Put them back in any order."
    },
    {
      "id": "perfect_start",
      "n": 1,
      "name": "Perfect Start",
      "when": "Your turn",
      "text": "Lights out and away! Lap 1: Pull 2. Any other lap: Pull 1."
    },
    {
      "id": "late_braking",
      "n": 1,
      "name": "Late Braking",
      "when": "Your turn",
      "text": "Your Overtake move costs 1⚡ less this turn."
    }
  ]
};
