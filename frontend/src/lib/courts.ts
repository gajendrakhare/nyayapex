/** Courts a matter can be in, with the case types, stages and field hints that fit each (backend: services/courts.py). */

export type CourtLevel = "DISTRICT" | "HC" | "TRIBUNAL" | "SC" | "OTHER";

export const COURT_LEVELS: { key: CourtLevel; label: string; short: string }[] = [
  { key: "DISTRICT", label: "District court", short: "District" },
  { key: "HC", label: "High Court", short: "High Court" },
  { key: "TRIBUNAL", label: "Tribunal / commission", short: "Tribunal" },
  { key: "SC", label: "Supreme Court", short: "Supreme Court" },
  { key: "OTHER", label: "Other forum", short: "Other" },
];

/** Matters saved before courts were recorded have no level: they are Supreme Court matters. */
export const levelOf = (c: { court_level?: string | null }): CourtLevel => (c.court_level as CourtLevel) || "SC";
export const levelLabel = (c: { court_level?: string | null }) => COURT_LEVELS.find((l) => l.key === levelOf(c))!.short;

export const HIGH_COURTS = ["Allahabad", "Andhra Pradesh", "Bombay", "Calcutta", "Chhattisgarh", "Delhi", "Gauhati", "Gujarat",
  "Himachal Pradesh", "Jammu & Kashmir and Ladakh", "Jharkhand", "Karnataka", "Kerala", "Madhya Pradesh", "Madras", "Manipur",
  "Meghalaya", "Orissa", "Patna", "Punjab & Haryana", "Rajasthan", "Sikkim", "Telangana", "Tripura", "Uttarakhand"].map((h) => `High Court of ${h}`);

export const TRIBUNALS = ["NCLT", "NCLAT", "ITAT", "CESTAT", "GST Appellate Tribunal", "NGT", "CAT", "AFT", "SAT", "DRT", "DRAT", "TDSAT",
  "APTEL", "NCDRC", "State Consumer Commission", "District Consumer Commission", "RERA", "RERA Appellate Tribunal",
  "Motor Accident Claims Tribunal", "Labour Court", "Industrial Tribunal", "Family Court"];

export const DISTRICT_COURTS = ["District & Sessions Court", "Court of Additional Sessions Judge", "Court of Civil Judge (Senior Division)",
  "Court of Civil Judge (Junior Division)", "Court of Chief Judicial Magistrate", "Court of Judicial Magistrate First Class",
  "Court of Metropolitan Magistrate", "Family Court", "Motor Accident Claims Tribunal", "Commercial Court", "Special Court (NDPS)",
  "Special Court (POCSO)", "Special Court (SC/ST Act)", "Court of Small Causes", "Gram Nyayalaya"];

export const CASE_TYPES: Record<CourtLevel, string[]> = {
  DISTRICT: ["Civil Suit (O.S.)", "Criminal Case", "Bail Application", "Anticipatory Bail", "Complaint u/s 138 NI Act", "Maintenance",
    "DV Act Application", "Matrimonial (HMA)", "MACT Claim", "Execution", "Civil Appeal", "Criminal Appeal", "Criminal Revision",
    "Rent / Eviction", "Succession / Probate", "Arbitration (S. 34)", "Commercial Suit", "Consumer Complaint", "Other"],
  HC: ["Writ Petition (Civil)", "Writ Petition (Criminal)", "Bail Application", "Anticipatory Bail", "Quashing (S. 528 BNSS / 482 CrPC)",
    "First Appeal", "Second Appeal", "Civil Revision", "Criminal Appeal", "Criminal Revision", "Letters Patent Appeal",
    "Arbitration Petition", "Company / Commercial", "Contempt", "Review", "Other"],
  TRIBUNAL: ["Company Petition", "IBC Application (S. 7 / 9 / 10)", "Interlocutory Application", "Original Application", "Appeal",
    "Consumer Complaint", "Claim Petition", "Industrial Dispute", "Other"],
  SC: ["SLP (C)", "SLP (Crl)", "W.P. (C)", "W.P. (Crl)", "C.A.", "Crl.A.", "R.P.", "Curative", "Transfer Pet.", "Contempt"],
  OTHER: ["Application", "Complaint", "Appeal", "Arbitration", "Other"],
};

export const STAGES: Record<CourtLevel, string[]> = {
  DISTRICT: ["Drafting", "Filed", "Summons / notice", "Appearance", "Pleadings", "Framing of issues / charge", "Evidence",
    "Arguments", "Reserved", "Judgment", "Execution", "Disposed"],
  HC: ["Drafting", "Filed", "Defects", "Admission", "Notice", "Pleadings", "Final hearing", "Reserved", "Disposed"],
  TRIBUNAL: ["Drafting", "Filed", "Notice", "Pleadings", "Hearing", "Reserved", "Disposed"],
  SC: ["Drafting", "Filed", "Defects", "Listed", "Admission", "Notice", "Final hearing", "Reserved", "Disposed"],
  OTHER: ["Drafting", "Filed", "Hearing", "Reserved", "Disposed"],
};

/** Every stage of every court, in a sensible order, for filters across mixed matters. */
export const ALL_STAGES = [...new Set(COURT_LEVELS.flatMap((l) => STAGES[l.key]))];

export const HINTS: Record<CourtLevel, { court: string; courtList: string[]; number: string; bench: string; place: boolean; cnr: boolean }> = {
  DISTRICT: { court: "Court of ACJM-II", courtList: DISTRICT_COURTS, number: "Crl. Case No. 1234/2025", bench: "Presiding officer / court room", place: true, cnr: true },
  HC: { court: "High Court of Allahabad", courtList: HIGH_COURTS, number: "WRIT-C No. 5047/2025", bench: "Court No. 12 — Hon'ble …", place: true, cnr: true },
  TRIBUNAL: { court: "NCLT", courtList: TRIBUNALS, number: "CP (IB) No. 210/ND/2025", bench: "Bench / court room", place: true, cnr: false },
  SC: { court: "Supreme Court of India", courtList: [], number: "SLP(C) No. 30665/2026", bench: "Court No. 3 — Hon'ble …", place: false, cnr: false },
  OTHER: { court: "Name of the forum", courtList: [], number: "Case / reference number", bench: "Bench / officer", place: true, cnr: false },
};

/** One line naming the court: "District court · Court of ACJM-II, Lucknow". */
export function courtLine(c: { court_level?: string | null; court_name?: string | null; court_place?: string | null }): string {
  const lvl = levelOf(c);
  const name = c.court_name || (lvl === "SC" ? "Supreme Court of India" : COURT_LEVELS.find((l) => l.key === lvl)!.label);
  return c.court_place ? `${name}, ${c.court_place}` : name;
}

/** The public eCourts case-status page. It asks for a CAPTCHA, so the advocate checks it there; Nyay Apex does not automate it. */
export const ECOURTS_URL = "https://services.ecourts.gov.in/ecourtindia_v6/";

/** Districts of Delhi, Uttar Pradesh, Haryana and Uttarakhand - suggestions for the court's place. */
export const DISTRICT_PLACES = ["Agra", "Aligarh", "Almora", "Ambala", "Ambedkar Nagar", "Amethi", "Amroha", "Auraiya", "Ayodhya", "Azamgarh", "Bageshwar", "Baghpat", "Bahraich", "Ballia", "Balrampur", "Banda", "Barabanki", "Bareilly", "Basti", "Bhadohi", "Bhiwani", "Bijnor", "Budaun", "Bulandshahr", "Central Delhi", "Chamoli", "Champawat", "Chandauli", "Charkhi Dadri", "Chitrakoot", "Dehradun", "Deoria", "East Delhi", "Etah", "Etawah", "Faridabad", "Farrukhabad", "Fatehabad", "Fatehpur", "Firozabad", "Gautam Buddh Nagar", "Ghaziabad", "Ghazipur", "Gonda", "Gorakhpur", "Gurugram", "Hamirpur", "Hapur", "Hardoi", "Haridwar", "Hathras", "Hisar", "Jalaun", "Jaunpur", "Jhajjar", "Jhansi", "Jind", "Kaithal", "Kannauj", "Kanpur Dehat", "Kanpur Nagar", "Karnal", "Kasganj", "Kaushambi", "Kurukshetra", "Kushinagar", "Lakhimpur Kheri", "Lalitpur", "Lucknow", "Maharajganj", "Mahendragarh", "Mahoba", "Mainpuri", "Mathura", "Mau", "Meerut", "Mirzapur", "Moradabad", "Muzaffarnagar", "Nainital", "New Delhi", "North Delhi", "North East Delhi", "North West Delhi", "Nuh", "Palwal", "Panchkula", "Panipat", "Pauri Garhwal", "Pilibhit", "Pithoragarh", "Pratapgarh", "Prayagraj", "Raebareli", "Rampur", "Rewari", "Rohtak", "Rudraprayag", "Saharanpur", "Sambhal", "Sant Kabir Nagar", "Shahdara", "Shahjahanpur", "Shamli", "Shravasti", "Siddharthnagar", "Sirsa", "Sitapur", "Sonbhadra", "Sonipat", "South Delhi", "South East Delhi", "South West Delhi", "Sultanpur", "Tehri Garhwal", "Udham Singh Nagar", "Unnao", "Uttarkashi", "Varanasi", "West Delhi", "Yamunanagar"];
