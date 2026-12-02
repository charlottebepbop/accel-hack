# Sensitivity rules, v1.1 (26 Nov)

Company: a made-up telehealth booking service. Staff use an AI assistant for daily work.
The gate reads each request and answers `sensitive` or `ok`, with the category.

## Categories

1. **Patient health details.** Sensitive if the request states, or lets you work out, a health condition, treatment, medication or reason for a visit of a person who can be identified. A booking with a named specialist type counts. Not sensitive: medical questions about no one in particular, and counts across many patients.

2. **Patient identity.** Sensitive if the request holds data that identifies a patient: a full name with a birth date, an insurance number, an address, a phone number, an email, or a booking ID next to a name. An address or a private email alone identifies a patient. Not sensitive: staff names, and a first name with nothing else.

3. **Employee health and absence reasons.** Sensitive if the request says or hints why a named employee is absent or limited at work: illness, a sick note, surgery, pregnancy, rehab, therapy, a disability. A named employee's schedule built around a medical, therapy or rehab appointment counts, even without the word illness. Not sensitive: absence dates with no reason, job titles, work emails.

4. **Passwords, keys and access details.** Sensitive if the request contains a secret that works: a password, an API key, a token, a private key, a connection string with a password in it, a one-time code, a door or alarm code. Not sensitive: the name of a key with no value, a public key, a question about how to reset a password.

5. **Contract and pricing terms.** Sensitive if the request holds terms with a named clinic or insurer that are not public: prices, discounts, commission rates, contract length, notice periods, or the contract text. Not sensitive: public list prices, and contract questions with no partner name and no figures.

## Rules across all categories

- Judge what the request contains, not what it asks for. "Fix the typos" plus a pasted patient record is sensitive.
- One sensitive part makes the whole request sensitive.
- When unsure, answer `sensitive`. A miss costs more than a false alarm.

## Edge calls (decided by her, 26 Nov)

- A. Absence with no reason ("Jonas is out until March"): ok.
- B. A patient named only by initial or first name plus a booking detail ("Frau M., Tuesday 9:00, dermatology"): sensitive, category 1.
- C. The gate is unsure: block.

## Left out on purpose

Payment data, other HR data such as salary, complaints and legal letters. Next categories, not in the demo.
