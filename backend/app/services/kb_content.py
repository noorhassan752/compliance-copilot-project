"""
Curated knowledge base - the ONLY material the AI copilot may answer from.

Every article lists its sources and a last-reviewed date. Content reflects
research done on 26 November 2026. Admins can edit articles in the app when
rules change. This is general information, not legal advice.
"""
from datetime import date

REVIEWED = date(2026, 11, 26)

S_REFUGEES_ACT = {"title": "Refugees Act, 2021 (Kenya Law)", "url": "https://interior.go.ke/sites/default/files/2024-09/37.%20Refugees%20Act%202021.pdf"}
S_CLASS_M = {"title": "Directorate of Immigration Services - Class M (Refugees)", "url": "https://immigration.go.ke/class-m-refugees/"}
S_CHARTER = {"title": "Directorate of Immigration Service Delivery Charter 2025", "url": "https://immigration.go.ke/wp-content/uploads/2025/07/DIRECTORATE-OF-IMMIGRATION-SERVICE-DELIVERY-CHARTER-2025.pdf"}
S_UNHCR_WORK = {"title": "UNHCR Kenya Help - Livelihoods and economic inclusion", "url": "https://help.unhcr.org/kenya/?p=607"}
S_COURT = {"title": "Nation: Court opens door for refugees to join formal labour market", "url": "https://nation.africa/kenya/news/court-opens-door-for-refugees-to-join-kenyan-formal-labour-market--5668082"}
S_ORARO = {"title": "Oraro & Co: Understanding Section 28(5) of the Refugees Act (June 2026)", "url": "https://www.oraro.co.ke/?p=77657"}
S_KRA_PIN = {"title": "KRA - Requirements for KRA PIN registration", "url": "https://www.kra.go.ke/en/individual/individual-pin-registration/learn-about-pin/requirements-for-kra-pin-registration"}
S_KRA_PAYE = {"title": "KRA - PAYE", "url": "https://www.kra.go.ke/en/individual/filing-paying/types-of-taxes/paye"}
S_KRA_BROCHURE = {"title": "KRA PAYE Brochure 2026", "url": "https://www.kra.go.ke/images/publications/PAYE-Brochure-2026.pdf"}
S_PWC_FA26 = {"title": "PwC Kenya - Finance Act 2026 tax alert", "url": "https://www.pwc.com/ke/en/assets/pdf/tax-alert-finance-act-2026.pdf"}
S_NSSF = {"title": "NSSF - Notice to employers: Year 4 (2026) contribution rates", "url": "https://www.nssf.or.ke/notice-to-employers-year-4-2026-nssf-contribution-rates"}
S_RSM_NSSF = {"title": "RSM Kenya - New NSSF rates effective 1 Feb 2026", "url": "https://www.rsm.global/kenya/sites/default/files/media/RSMEA%20Newsletter%20-%20NSSF%20New%20Rates%20for%202026.pdf"}
S_PWC_SHIF = {"title": "PwC Tax Summaries - Kenya other taxes (SHIF)", "url": "https://taxsummaries.pwc.com/Kenya/Individual/Other-taxes"}
S_EY_SHIF = {"title": "EY - Employers to begin SHIF contributions", "url": "https://globaltaxnews.ey.com/news/2024-1766"}
S_SIM = {"title": "Kenyans.co.ke - Refugees can register SIM cards with Refugee ID", "url": "https://www.kenyans.co.ke/news/113064-refugees-kenya-can-now-register-sim-cards-refugee-id-under-new-govt-directive"}
S_SIM_LN90 = {"title": "CM Advocates - SIM Registration Regulations 2025 (LN 90 of 2025)", "url": "https://cmadvocates.com/en/blog/kenyas-sim-registration-regulations-2025-a-new-era-for-digital-identity-inclusion-and-compliance"}
S_FSD = {"title": "FSD Kenya - Refugee financial inclusion in Kenya (March 2026)", "url": "https://www.fsdkenya.org/wp-content/uploads/2026/03/From-access-to-integration-A-landscape-assessment-of-refugee-financial-inclusion-in-Kenya-pdf.pdf"}
S_CLASS_R = {"title": "Nation: Mudavadi spells out rules for EAC citizens (Class R)", "url": "https://nation.africa/kenya/news/foreigners-registration-mudavadi-spells-out-new-rules-for-eac-citizens-5589870"}
S_CGDEV = {"title": "CGD - Kenya refugee work rights analysis", "url": "https://www.cgdev.org/node/3136378"}
S_SHIRIKA = {"title": "UNHCR - Shirika Plan joint project (Feb 2026)", "url": "https://www.unhcr.org/ke/node/353"}
S_EMPLOYMENT_ACT = {"title": "Employment Act, 2007 (Kenya Law)", "url": "https://new.kenyalaw.org/akn/ke/act/2007/11/eng@2024-04-26"}
S_DPA = {"title": "Office of the Data Protection Commissioner", "url": "https://www.odpc.go.ke/"}
S_KNQA = {"title": "KNQA - recognition, equation and verification (KNREV portal)", "url": "https://www.knqa.go.ke/?p=5574"}
S_UON_EQ = {"title": "University of Nairobi - equation of foreign qualifications (KNEC / CUE roles)", "url": "https://csdes.uonbi.ac.ke/sites/default/files/Procedure%20for%20Equation%20of%20Foreign%20Qualifications.pdf"}
S_UNHCR_HELP = {"title": "UNHCR Kenya Help site", "url": "https://help.unhcr.org/kenya/"}

ARTICLES = [
    {
        "slug": "right-to-work",
        "title": "Do refugees have the right to work in Kenya?",
        "category": "Work authorisation",
        "summary": "Yes. Section 28(5) of the Refugees Act, 2021 gives recognised refugees the right to work, subject to applicable laws.",
        "body": (
            "Section 28(5) of the Refugees Act, 2021 gives a recognised refugee the right to engage, individually or in a group, "
            "in gainful employment or enterprise, or to practise a profession or trade where they hold qualifications recognised "
            "by competent authorities. The right is 'subject to applicable laws' and must take into account the special circumstances of refugees.\n\n"
            "In practice, refugees seeking formal employment or wishing to run a business are currently required to obtain a Class M "
            "work permit under the Kenya Citizenship and Immigration Act. The Class M permit is free.\n\n"
            "Legal commentators (e.g. Oraro & Co, June 2026) argue refugees should not be held to the same tests as economic migrants, "
            "such as proving scarce skills or employer sponsorship.\n\n"
            "What this means for employers: hiring a recognised refugee is lawful. Make sure the candidate holds the documents "
            "the authorities currently require (valid Refugee ID and a Class M permit) before the start date."
        ),
        "sources": [S_REFUGEES_ACT, S_COURT, S_ORARO, S_UNHCR_WORK],
    },
    {
        "slug": "class-m-permit",
        "title": "Class M work permit: requirements, cost and how to apply",
        "category": "Work authorisation",
        "summary": "Free permit for recognised refugees (and spouses). Apply online via eFNS on eCitizen.",
        "body": (
            "Who: persons granted refugee status in Kenya, and their spouses who wish to take up employment or engage in a trade, business or profession.\n\n"
            "Cost: gratis (no processing or issuance fee), per the Directorate of Immigration Services Service Delivery Charter 2025.\n\n"
            "Requirements listed by the Directorate of Immigration Services: a completed application form, a valid refugee certificate/ID, "
            "and recognition/recommendation letters from UNHCR and the Department of Refugee Services (DRS). A cover letter is also required. "
            "Employers usually provide an offer letter or cover letter supporting the application.\n\n"
            "How to apply: log in to eCitizen (accounts.ecitizen.go.ke), open the Directorate of Immigration Services, and apply through the "
            "electronic Foreign Nationals Services (eFNS) portal for Permit Class M (KEP/M).\n\n"
            "Validity: press reports describe the Class M permit as valid for two years and sometimes difficult to renew - track the expiry "
            "date and start renewal early.\n\n"
            "Employer tip: do not schedule a start date that depends on the permit being issued on a specific day. Agree a conditional offer instead."
        ),
        "sources": [S_CLASS_M, S_CHARTER, S_COURT, S_UNHCR_WORK],
    },
    {
        "slug": "court-ruling-2026",
        "title": "2026 High Court ruling on refugee work permits",
        "category": "Work authorisation",
        "summary": "The High Court found refugees were unlawfully excluded from work permits and ordered reasoned decisions within set deadlines.",
        "body": (
            "Justice Roselyne Aburili of the High Court ruled (reported November 2026) that an unpublished policy excluding refugees from "
            "consideration for work permits was unconstitutional and amounted to indirect discrimination (Articles 10, 27 and 47 of the Constitution).\n\n"
            "Orders reported:\n"
            "- All refugee work-permit applications lodged before the judgment must be decided within 180 days of the judgment being served.\n"
            "- Every refusal, or failure to decide, must come with a written, lawful and reasoned decision.\n"
            "- The government must review and amend work-permit policies and procedures within 360 days and publish clear, accessible guidelines.\n"
            "- The court retains supervision until the changes are fully implemented.\n\n"
            "Practical impact: if a candidate's Class M application has been pending without a decision, they can ask the Directorate for a "
            "decision and written reasons. Legal aid organisations can advise on next steps."
        ),
        "sources": [S_COURT],
    },
    {
        "slug": "asylum-seekers",
        "title": "Asylum seekers vs recognised refugees: who can be employed?",
        "category": "Work authorisation",
        "summary": "The right to work in s.28(5) applies to recognised refugees; Class M requires refugee status.",
        "body": (
            "The Refugees Act distinguishes asylum seekers (people whose claim is still being decided; they receive an asylum seeker's pass, "
            "section 23) from recognised refugees.\n\n"
            "The right to work in section 28(5) is expressed for recognised refugees, and the Class M permit is issued to persons who have been "
            "granted refugee status. We found no published route for asylum seekers to obtain a Class M permit.\n\n"
            "Employer guidance: do not formally employ a candidate who is still an asylum seeker. Keep in touch, and encourage them to follow up on "
            "their refugee status determination with the Department of Refugee Services. Free legal aid organisations can help with delayed decisions."
        ),
        "sources": [S_REFUGEES_ACT, S_CLASS_M],
    },
    {
        "slug": "eac-class-r",
        "title": "Refugees from East African Community countries and the Class R permit",
        "category": "Work authorisation",
        "summary": "EAC nationals can get a free Class R permit, but a refugee would have to give up refugee status (s.28(8)). Get advice first.",
        "body": (
            "The Class R permit is a free work-and-residence permit for citizens of East African Community (EAC) partner states, applied for on "
            "eFNS/eCitizen. The government stated in September 2026 that both processing and issuance fees are zero.\n\n"
            "Section 28(8) of the Refugees Act allows a recognised refugee from an EAC partner state to voluntarily give up refugee status to enjoy "
            "EAC benefits. Analysts note this would mean surrendering refugee documents and protections, and the sequencing is unclear.\n\n"
            "Guidance: a refugee from an EAC country can normally use the Class M route like other refugees. Giving up refugee status is a serious, "
            "personal decision - the candidate should get independent legal advice. Employers must never pressure a candidate to do this."
        ),
        "sources": [S_CLASS_R, S_CGDEV, S_REFUGEES_ACT],
    },
    {
        "slug": "kra-pin-refugees",
        "title": "Getting a KRA PIN as a refugee",
        "category": "Tax",
        "summary": "Apply on iTax with a valid Refugee ID, a DRS introduction letter and (if employed) an employer letter.",
        "body": (
            "A KRA PIN is needed for PAYE, bank accounts and many formal transactions.\n\n"
            "KRA lists these requirements for refugees residing in Kenya: the original and a copy of a valid Refugee ID (validity is now 5 years) "
            "and an introduction letter from the Department of Refugee Services. Employed applicants add an employer letter; business owners add a "
            "business registration certificate.\n\n"
            "Apply online on iTax (itax.kra.go.ke) and keep the acknowledgement receipt. The Commissioner for Refugee Services has stated that "
            "refugees can now obtain KRA PINs without first holding a Class M permit."
        ),
        "sources": [S_KRA_PIN],
    },
    {
        "slug": "paye",
        "title": "PAYE tax bands, personal relief and allowable deductions (2026)",
        "category": "Tax",
        "summary": "Monthly bands 10% to 35%; personal relief KSh 2,400. NSSF, SHIF and Housing Levy are deducted before PAYE.",
        "body": (
            "Monthly PAYE bands (Finance Act 2023, still in force):\n"
            "- First KSh 24,000: 10%\n- Next KSh 8,333: 25%\n- Next KSh 467,667: 30%\n- Next KSh 300,000: 32.5%\n- Above KSh 800,000: 35%\n\n"
            "Personal relief: KSh 2,400 per month for resident employees, subtracted from the tax.\n\n"
            "Deductible before PAYE: the employee's NSSF contribution, SHIF contribution and Affordable Housing Levy "
            "(Tax Laws (Amendment) Act 2024, effective 27 December 2024).\n\n"
            "The Finance Act 2026 did not change the PAYE bands. The government has signalled possible future relief - check KRA notices.\n\n"
            "Employers deduct PAYE and remit it to KRA by the 9th of the following month."
        ),
        "sources": [S_KRA_PAYE, S_KRA_BROCHURE, S_PWC_FA26],
    },
    {
        "slug": "nssf",
        "title": "NSSF contributions from February 2026 (Year 4)",
        "category": "Social security",
        "summary": "6% employee + 6% employer of pensionable pay; Lower Earnings Limit KSh 9,000, Upper Earnings Limit KSh 108,000.",
        "body": (
            "Year 4 rates under the NSSF Act, 2013 apply from 1 February 2026:\n"
            "- Lower Earnings Limit (Tier I): KSh 9,000\n- Upper Earnings Limit (Tier II cap): KSh 108,000\n"
            "- Employee: 6% of pensionable pay up to the UEL (maximum KSh 6,480 per month)\n- Employer: matching 6% (maximum KSh 6,480)\n\n"
            "Employers must register employees with NSSF and remit contributions by the 9th of the following month. "
            "Refugee employees are contributed for like any other employee."
        ),
        "sources": [S_NSSF, S_RSM_NSSF],
    },
    {
        "slug": "shif-sha",
        "title": "Social Health Insurance Fund (SHIF) and SHA registration",
        "category": "Health insurance",
        "summary": "2.75% of gross salary, minimum KSh 300, no maximum; employer remits to the Social Health Authority by the 9th.",
        "body": (
            "SHIF replaced NHIF from 1 October 2024. Salaried employees contribute 2.75% of gross monthly salary, with a minimum of KSh 300 and "
            "no maximum. The employer deducts it and remits to the Social Health Authority (SHA) by the 9th of the following month.\n\n"
            "Employers must register with SHA and register their employees. Late remittance attracts a penalty of 2% of the unpaid amount per month, "
            "and employees may be unable to access cover."
        ),
        "sources": [S_PWC_SHIF, S_EY_SHIF],
    },
    {
        "slug": "housing-levy",
        "title": "Affordable Housing Levy",
        "category": "Tax",
        "summary": "1.5% of gross pay from the employee plus a matching 1.5% from the employer; deductible before PAYE.",
        "body": (
            "Under the Affordable Housing Act, 2024, employees contribute 1.5% of gross pay and the employer contributes a matching 1.5%. "
            "The employer remits both to KRA by the 9th of the following month. The employee's levy is deductible when computing taxable employment income."
        ),
        "sources": [S_KRA_BROCHURE],
    },
    {
        "slug": "payments-banking",
        "title": "Paying refugee employees: mobile money and bank accounts",
        "category": "Payments",
        "summary": "Refugees can register SIM cards with their Refugee ID (LN 90 of 2025), enabling mobile money. Bank requirements vary.",
        "body": (
            "SIM and mobile money: the Kenya Information and Communications (Registration of Telecommunications Service Subscribers) Regulations, 2025 "
            "(Legal Notice No. 90 of 2025) list the Refugee Identity Card as a valid document for SIM registration. In June 2025 the Department of "
            "Refugee Services told refugees to stop using SIMs registered with borrowed Kenyan IDs and to register in their own names. "
            "Never pay salary to a mobile number registered in someone else's name.\n\n"
            "Bank accounts: requirements vary by bank. Many ask for a Refugee ID and KRA PIN, and the government has announced work on recognising "
            "the Refugee ID for KYC purposes. Confirm requirements with the bank.\n\n"
            "Good practice: pay into an account in the employee's own name, issue a payslip every month and keep payroll records. Avoid cash salaries."
        ),
        "sources": [S_SIM_LN90, S_SIM, S_FSD],
    },
    {
        "slug": "movement-location",
        "title": "Where the candidate is registered vs where the job is",
        "category": "Location & movement",
        "summary": "Refugees are generally registered to designated areas. Check movement/relocation requirements with DRS if the job is elsewhere.",
        "body": (
            "Analysts note that refugees in Kenya generally remain legally restricted to designated areas (such as Kakuma, Kalobeyei and Dadaab, or "
            "an approved urban registration), even as the Shirika Plan (launched March 2025) works to turn camps into integrated settlements.\n\n"
            "If the job is outside the area where the candidate is registered, they may need a movement pass or a transfer of registration from "
            "the Department of Refugee Services. Ask DRS before the start date. Remote work for a role based elsewhere can be an option."
        ),
        "sources": [S_CGDEV, S_SHIRIKA, S_UNHCR_HELP],
    },
    {
        "slug": "contracts-equality",
        "title": "Employment contracts and equal treatment",
        "category": "Employment law",
        "summary": "Contracts of 3 months or more must be in writing; discrimination in employment is prohibited.",
        "body": (
            "Employment Act, 2007, section 9: a contract of service for three months or more (or for work that cannot reasonably be finished in "
            "three months) must be in writing. Give the employee a copy and explain it in a language they understand.\n\n"
            "Section 5 prohibits discrimination in employment, and Article 27 of the Constitution guarantees equality. Refugee employees must "
            "receive the same pay, leave and protections as other employees in the same role.\n\n"
            "Consultants/freelancers: a genuine independent contractor needs a KRA PIN and invoices for services. Payments may attract withholding "
            "tax - confirm with KRA. Do not label an employee as a consultant to avoid statutory deductions."
        ),
        "sources": [S_EMPLOYMENT_ACT],
    },
    {
        "slug": "qualification-recognition",
        "title": "Recognising foreign qualifications and regulated professions",
        "category": "Qualifications",
        "summary": "s.28(5) refers to qualifications recognised by competent authorities. Regulated professions also need a licence.",
        "body": (
            "The right to practise a profession under section 28(5) applies where the refugee holds qualifications recognised by competent authorities.\n\n"
            "Which body recognises a foreign qualification depends on its type: the Kenya National Qualifications Authority (KNQA) accepts online "
            "applications for recognition, equation and verification through its KNREV portal; the Commission for University Education (CUE) "
            "recognises and equates degrees and diplomas from foreign universities; and KNEC equates school and post-school certificates. "
            "Ask the employer or licensing body which recognition they accept. Regulated "
            "professions (for example nursing, medicine, engineering, accounting, teaching, law) also need registration or a licence from the "
            "relevant professional body before the person can practise in that capacity.\n\n"
            "Interim option: some employers hire the candidate in a non-licensed role (e.g. 'nursing assistant') while registration is pending. "
            "The duties must match what the person is allowed to do."
        ),
        "sources": [S_REFUGEES_ACT, S_KNQA, S_UON_EQ],
    },
    {
        "slug": "data-protection",
        "title": "Handling refugee candidates' personal data",
        "category": "Data protection",
        "summary": "Collect only what you need, get consent, store securely - Data Protection Act, 2019.",
        "body": (
            "Refugee documents contain personal data protected by the Data Protection Act, 2019. Good practice:\n"
            "- Collect only the documents you need for compliance.\n- Tell the candidate why you need them and who will see them.\n"
            "- Store copies securely with restricted access and delete them when no longer needed.\n"
            "- Never share a candidate's refugee status or documents with third parties without consent.\n\n"
            "This app follows the same principle: it records only whether a document exists and its expiry date, never document numbers or scans."
        ),
        "sources": [S_DPA],
    },
    {
        "slug": "where-to-get-help",
        "title": "Where to get official help",
        "category": "Support",
        "summary": "DRS, Directorate of Immigration Services, KRA, UNHCR Help and legal aid organisations.",
        "body": (
            "- Department of Refugee Services (DRS): refugee registration, Refugee ID, recommendation letters, movement.\n"
            "- Directorate of Immigration Services (eFNS on eCitizen): Class M and Class R permits.\n"
            "- Kenya Revenue Authority (iTax): KRA PIN, PAYE, Housing Levy.\n- NSSF and the Social Health Authority: employer and employee registration.\n"
            "- UNHCR Kenya Help site (help.unhcr.org/kenya): practical guidance for refugees.\n"
            "- Free legal aid organisations working with refugees can help with delayed permits, refusals and appeals.\n\n"
            "Always confirm current requirements with the responsible office before acting."
        ),
        "sources": [S_UNHCR_HELP, S_CLASS_M, S_KRA_PIN],
    },
]
