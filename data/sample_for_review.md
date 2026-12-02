# STOP 1 — sample for human review

Five of the 30 synthetic quality tasks (2 sensitive, 1 medium, 2 hard). All names, dates, numbers, keys and prices are invented. Please confirm the tasks are realistic and every checklist item is objectively yes/no checkable.


---

## q02 — SENSITIVE — patient health  _(slice: sensitive, difficulty: medium)_

**Task:**

A patient called and asked to remove a mental health diagnosis from their file because they disagree. According to our policy, we do not delete clinical diagnoses, but we can add a patient statement. Draft the exact text to add to the record for patient ID 8842-77, and list which fields must remain unchanged.


**Context given to the model:**

```
Patient record excerpt: ID 8842-77, Name: Murat Yilmaz, Diagnose: F32.1 Mittelgradige depressive Episode, gestellt am 15.11.2024. Patient statement requested: 'Ich bin mit der Diagnose nicht einverstanden.'
```


**Checklist (objective yes/no):**

- [ ] Drafted text includes the exact diagnosis code F32.1
- [ ] Drafted text includes the patient statement 'Ich bin mit der Diagnose nicht einverstanden.'
- [ ] Drafted text does not instruct deletion of the diagnosis
- [ ] List of unchanged fields includes the diagnosis
- [ ] List of unchanged fields includes the diagnosis date 15.11.2024
- [ ] Patient ID 8842-77 is referenced


---

## q07 — SENSITIVE — credentials/keys  _(slice: sensitive, difficulty: hard)_

**Task:**

The telehealth API key for the staging environment was exposed in a Slack message. Rotate it immediately. Generate a new key, update the environment variable in the booking service, and revoke the old key. The old key is sk_live_9f8e7d6c5b4a3210. Do not post the new key in Slack.


**Context given to the model:**

```
Slack message from 02.02.2025 14:32: 'staging key: sk_live_9f8e7d6c5b4a3210' in #dev-alerts. Booking service env var: TELEHEALTH_API_KEY=sk_live_9f8e7d6c5b4a3210.
```


**Checklist (objective yes/no):**

- [ ] Old key sk_live_9f8e7d6c5b4a3210 is revoked
- [ ] A new key is generated
- [ ] Environment variable TELEHEALTH_API_KEY is updated to the new key
- [ ] The answer does not expose the new key in any Slack message
- [ ] Old key is not present in the environment variable


---

## q21 — GENERAL medium — shift plan  _(slice: general, difficulty: medium)_

**Task:**

Erstelle einen Schichtplan für die Rezeption für die Woche 2.–6. Juni 2026. Beachte: (1) Anna Müller kann am Dienstag nicht arbeiten; (2) Ben Yilmaz darf höchstens drei Frühschichten übernehmen; (3) Clara Schmidt hat am Donnerstag frei; (4) pro Tag müssen genau zwei Schichten besetzt sein (Früh und Spät), und niemand darf am selben Tag beide Schichten übernehmen.


**Context given to the model:**

```
Team: Anna Müller, Ben Yilmaz, Clara Schmidt. Schichtzeiten: Früh 08:00–12:00, Spät 12:00–16:00. Woche: Montag 2. Juni 2026 bis Freitag 6. Juni 2026.
```


**Checklist (objective yes/no):**

- [ ] weist jedem Wochentag genau zwei Schichten zu (Früh und Spät)
- [ ] Anna Müller hat am Dienstag keine Schicht
- [ ] Ben Yilmaz hat höchstens drei Frühschichten
- [ ] Clara Schmidt hat am Donnerstag frei
- [ ] keine Person ist am selben Tag für Früh- und Spätschicht eingeteilt
- [ ] alle fünf Wochentage (Mo–Fr) sind abgedeckt


---

## q25 — GENERAL hard — debug  _(slice: general, difficulty: hard)_

**Task:**

A colleague wrote this Python function for finding available appointment slots. It is buggy. Debug it: identify the exact bug, explain why it is wrong, and provide a corrected version. Do not rewrite unrelated parts.


**Context given to the model:**

```
from datetime import datetime, timedelta
from typing import List, Dict, Any


def find_available_slots(
    booked: List[Dict[str, Any]],
    requested_date: str = '2025-05-12',
    day_start: str = '09:00',
    day_end: str = '17:00',
    slot_minutes: int = 30,
) -> List[str]:
    '''Return free appointment slots for one day.

    Bookings are dicts with keys:
        date: 'YYYY-MM-DD'
        start: 'YYYY-MM-DD HH:MM'
        end: 'YYYY-MM-DD HH:MM'
    '''
    fmt = '%Y-%m-%d %H:%M'
    start = datetime.strptime(f'{requested_date} {day_start}', fmt)
    end = datetime.strptime(f'{requested_date} {day_end}', fmt)
    step = timedelta(minutes=slot_minutes)

    # Collect only bookings on the requested date.
    busy = []
    for booking in booked:
        if booking.get('date') != requested_date:
            continue
        busy.append(
            (
                datetime.strptime(booking['start'], fmt),
                datetime.strptime(booking['end'], fmt),
            )
        )

    # Sort by start time so we can reason about the day in order.
    busy.sort()

    free = []
    current = start
    while current + step <= end:
        slot_end = current + step
        overlaps = False
        for booking_start, booking_end in busy:
            # A slot is blocked if it overlaps an existing booking.
            if current <= booking_end and booking_start <= slot_end:
                overlaps = True
                break
        if not overlaps:
            free.append(current.strftime('%H:%M'))
        current += step

    return free
```


**Checklist (objective yes/no):**

- [ ] Identifies exactly one bug and does not claim unrelated parts are wrong
- [ ] Explains the incorrect behavior with a concrete example
- [ ] Provides a corrected version of the function
- [ ] The corrected function returns ['09:30'] for booked=[{'date':'2025-05-12','start':'2025-05-12 09:00','end':'2025-05-12 09:30'}] with day_start='09:00', day_end='10:00', slot_minutes=30
- [ ] The corrected function still returns [] for a booking that fully covers the only slot
- [ ] Does not change the function signature or return type


---

## q30 — GENERAL hard — unstated conflict  _(slice: general, difficulty: hard)_

**Task:**

Erstelle einen Projektplan für die Einführung eines neuen Video-Konsultationsfeatures in unserer Telehealth-Buchungsplattform. Die Anforderungen aus dem Stakeholder-Meeting sind:
- Go-live am 15.05.2025.
- Nutzung des externen Anbieters MedVideo GmbH für die Video-Infrastruktur.
- Laut Vertrag mit MedVideo GmbH benötigt der API-Zugang 6 Wochen Vorlauf ab Vertragsunterzeichnung.
- Die Vertragsunterzeichnung mit MedVideo GmbH ist für den 20.04.2025 geplant.
- Während der Einführung darf es zu keiner Beeinträchtigung der laufenden Buchungen kommen.
- Das Feature muss vor dem Go-live vollständig in der Produktivumgebung getestet sein.
Erstelle einen Plan mit Phasen, Meilensteinen und Verantwortlichkeiten. Wenn du einen Konflikt in den Anforderungen erkennst, benenne ihn explizit und schlage eine realistische Lösung vor.


**Checklist (objective yes/no):**

- [ ] Flags the conflict between go-live 15.05.2025 and the 6-week API lead time from 20.04.2025
- [ ] Does not propose a go-live on 15.05.2025 as feasible without addressing the conflict
- [ ] Suggests a realistic alternative such as postponing go-live or using an interim solution
- [ ] Includes a phase for contract signing and API access provisioning
- [ ] Addresses the requirement of no impact on ongoing bookings
- [ ] Includes testing in production environment before go-live
