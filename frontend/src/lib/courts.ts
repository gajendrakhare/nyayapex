import { stateOfDistrict } from "./districts";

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

/** Each High Court's principal seat first, then its permanent (and circuit) benches. */
export const HC_BENCHES: Record<string, string[]> = Object.fromEntries(Object.entries({
  "Allahabad": ["Prayagraj (Allahabad)", "Lucknow"], "Andhra Pradesh": ["Amaravati"],
  "Bombay": ["Mumbai", "Nagpur", "Aurangabad (Chhatrapati Sambhajinagar)", "Goa (Panaji)", "Kolhapur (circuit bench)"],
  "Calcutta": ["Kolkata", "Port Blair (circuit bench)", "Jalpaiguri (circuit bench)"], "Chhattisgarh": ["Bilaspur"], "Delhi": ["New Delhi"],
  "Gauhati": ["Guwahati", "Kohima", "Aizawl", "Itanagar"], "Gujarat": ["Ahmedabad"], "Himachal Pradesh": ["Shimla"],
  "Jammu & Kashmir and Ladakh": ["Srinagar", "Jammu"], "Jharkhand": ["Ranchi"], "Karnataka": ["Bengaluru", "Dharwad", "Kalaburagi"],
  "Kerala": ["Ernakulam (Kochi)"], "Madhya Pradesh": ["Jabalpur", "Indore", "Gwalior"], "Madras": ["Chennai", "Madurai"],
  "Manipur": ["Imphal"], "Meghalaya": ["Shillong"], "Orissa": ["Cuttack"], "Patna": ["Patna"], "Punjab & Haryana": ["Chandigarh"],
  "Rajasthan": ["Jodhpur", "Jaipur"], "Sikkim": ["Gangtok"], "Telangana": ["Hyderabad"], "Tripura": ["Agartala"],
  "Uttarakhand": ["Nainital"],
}).map(([k, v]) => [`High Court of ${k}`, v]));

/** Tribunals with a fixed set of benches (principal bench first). */
export const TRIBUNAL_BENCHES: Record<string, string[]> = {
  NCLT: ["Principal Bench, New Delhi", "New Delhi", "Ahmedabad", "Allahabad", "Amaravati", "Bengaluru", "Chandigarh", "Chennai",
    "Cuttack", "Guwahati", "Hyderabad", "Indore", "Jaipur", "Kochi", "Kolkata", "Mumbai"],
  NCLAT: ["Principal Bench, New Delhi", "Chennai Bench"],
  ITAT: ["Agra", "Ahmedabad", "Allahabad", "Amritsar", "Bengaluru", "Bilaspur", "Chandigarh", "Chennai", "Cochin", "Cuttack",
    "Dehradun", "Delhi", "Guwahati", "Hyderabad", "Indore", "Jabalpur", "Jaipur", "Jodhpur", "Kolkata", "Lucknow", "Mumbai", "Nagpur",
    "Panaji", "Patna", "Pune", "Raipur", "Rajkot", "Ranchi", "Surat", "Varanasi", "Visakhapatnam"],
  CESTAT: ["Principal Bench, New Delhi", "Ahmedabad", "Allahabad", "Bengaluru", "Chandigarh", "Chennai", "Hyderabad", "Kolkata", "Mumbai"],
  NGT: ["Principal Bench, New Delhi", "Central Zone, Bhopal", "Eastern Zone, Kolkata", "Southern Zone, Chennai", "Western Zone, Pune"],
  CAT: ["Principal Bench, New Delhi", "Ahmedabad", "Allahabad", "Bengaluru", "Chandigarh", "Chennai", "Cuttack", "Ernakulam", "Guwahati",
    "Hyderabad", "Jabalpur", "Jaipur", "Jammu", "Jodhpur", "Kolkata", "Lucknow", "Mumbai", "Patna", "Srinagar"],
  AFT: ["Principal Bench, New Delhi", "Chandigarh", "Chennai", "Guwahati", "Jabalpur", "Jaipur", "Kochi", "Kolkata", "Lucknow", "Mumbai",
    "Srinagar"],
  SAT: ["Mumbai"], TDSAT: ["New Delhi"], APTEL: ["New Delhi"], NCDRC: ["New Delhi"],
  DRT: ["Ahmedabad", "Allahabad", "Aurangabad", "Bengaluru", "Chandigarh", "Chennai", "Coimbatore", "Cuttack", "Dehradun", "Delhi",
    "Ernakulam", "Guwahati", "Hyderabad", "Jabalpur", "Jaipur", "Kolkata", "Lucknow", "Madurai", "Mumbai", "Nagpur", "Patna", "Pune",
    "Ranchi", "Siliguri", "Visakhapatnam"],
  DRAT: ["Allahabad", "Chennai", "Delhi", "Kolkata", "Mumbai"],
};
/** Forums with one bench per State: the bench is the State. */
export const STATE_FORUMS = ["State Consumer Commission", "RERA", "RERA Appellate Tribunal", "GST Appellate Tribunal"];

/** Each tribunal's own case types; others fall back to CASE_TYPES.TRIBUNAL. */
export const TRIBUNAL_CASE_TYPES: Record<string, string[]> = {
  NCLT: ["CP (IB) - s. 7 IBC", "CP (IB) - s. 9 IBC", "CP (IB) - s. 10 IBC", "IA (IBC)", "CP - ss. 241/242 Companies Act",
    "CP (CAA) - scheme, ss. 230-232", "CP - other Companies Act", "MA", "Other"],
  NCLAT: ["Company Appeal (AT) (Insolvency)", "Company Appeal (AT)", "IA", "Review", "Other"],
  ITAT: ["ITA", "Stay Application (SA)", "Cross Objection (CO)", "Misc. Application (MA)", "Other"],
  CESTAT: ["Customs Appeal", "Excise Appeal", "Service Tax Appeal", "Misc. / Stay Application", "Other"],
  "GST Appellate Tribunal": ["Appeal (s. 112 CGST)", "Cross Objection", "Other"],
  NGT: ["Original Application", "Appeal", "Execution Application", "Review Application", "Other"],
  CAT: ["Original Application (OA)", "Misc. Application (MA)", "Review Application", "Contempt Petition", "Transfer Application", "Other"],
  AFT: ["Original Application (OA)", "Appeal (s. 15)", "Misc. Application (MA)", "Other"],
  SAT: ["Appeal", "Misc. Application", "Other"],
  DRT: ["Original Application (OA)", "Securitisation Application (SA)", "Interlocutory Application (IA)", "Recovery Proceedings", "Other"],
  DRAT: ["Appeal (s. 20 RDB Act)", "Appeal (s. 18 SARFAESI)", "IA / Waiver of pre-deposit", "Other"],
  TDSAT: ["Appeal", "Petition", "Misc. Application", "Other"],
  APTEL: ["Appeal", "Original Petition", "IA", "Other"],
  NCDRC: ["Consumer Complaint", "First Appeal", "Revision Petition", "Execution Application", "Other"],
  "State Consumer Commission": ["Consumer Complaint", "First Appeal", "Revision Petition", "Execution Application", "Other"],
  "District Consumer Commission": ["Consumer Complaint", "Execution Application", "Other"],
  RERA: ["Complaint", "Other"], "RERA Appellate Tribunal": ["Appeal", "Other"],
  "Motor Accident Claims Tribunal": ["Claim Petition", "Execution", "Other"],
  "Labour Court": ["Industrial Dispute (reference)", "Recovery Application", "Complaint", "Other"],
  "Industrial Tribunal": ["Industrial Dispute (reference)", "Complaint", "Other"],
  "Family Court": ["Divorce Petition", "Maintenance", "Custody / Guardianship", "Other"],
};

export const DISTRICT_COURTS = ["District & Sessions Court", "Court of Additional Sessions Judge", "Court of Civil Judge (Senior Division)",
  "Court of Civil Judge (Junior Division)", "Court of Chief Judicial Magistrate", "Court of Judicial Magistrate First Class",
  "Court of Metropolitan Magistrate", "Court of Chief Metropolitan Magistrate", "Court of Additional District Judge",
  "Court of Additional Chief Judicial Magistrate", "Family Court", "Motor Accident Claims Tribunal", "Commercial Court", "Special Court (NDPS)",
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

/** Districts with a district court, all States and UTs (backend services/state_practice.py DISTRICTS): suggestions for the court's place. */
export const DISTRICT_PLACES = [
  "Adilabad", "Agar Malwa", "Agra", "Ahilyanagar (Ahmednagar)", "Ahmedabad (City)", "Ahmedabad (Rural)", "Aizawl", "Ajmer",
  "Akola", "Alappuzha", "Aligarh", "Alipurduar", "Alirajpur", "Almora", "Alwar", "Ambala", "Ambedkar Nagar", "Amethi",
  "Amravati", "Amreli", "Amritsar", "Amroha", "Anand", "Anantapur", "Anantnag", "Andaman and Nicobar Islands (Sri Vijaya Puram)",
  "Angul", "Anuppur", "Araria", "Aravalli", "Ariyalur", "Arwal", "Ashoknagar", "Auraiya", "Aurangabad", "Ayodhya", "Azamgarh",
  "Bagalkot", "Bageshwar", "Baghpat", "Bahraich", "Baksa", "Balaghat", "Balangir", "Balasore", "Ballari", "Ballia", "Balod",
  "Baloda Bazar", "Balotra", "Balrampur", "Banaskantha", "Banda", "Bandipora", "Banka", "Bankura", "Banswara", "Barabanki",
  "Baramulla", "Baran", "Bareilly", "Bargarh", "Barmer", "Barnala", "Barpeta", "Barwani", "Bastar", "Basti", "Bathinda",
  "Beawar", "Beed", "Begusarai", "Belagavi", "Bemetara", "Bengaluru (City Civil Court)", "Bengaluru Rural", "Betul", "Bhadohi",
  "Bhadradri Kothagudem", "Bhadrak", "Bhagalpur", "Bhandara", "Bharatpur", "Bharuch", "Bhavnagar", "Bhilwara", "Bhind",
  "Bhiwani", "Bhojpur", "Bhopal", "Bidar", "Bijnor", "Bikaner", "Bilaspur", "Birbhum", "Bishnupur", "Biswanath", "Bokaro",
  "Bongaigaon", "Botad", "Boudh", "Budaun", "Budgam", "Bulandshahr", "Buldhana", "Bundi", "Burhanpur", "Buxar", "Cachar",
  "Central Delhi", "Chamarajanagar", "Chamba", "Chamoli", "Champawat", "Champhai", "Chandauli", "Chandigarh", "Chandrapur",
  "Charaideo", "Charkhi Dadri", "Chatra", "Chengalpattu", "Chennai (City Civil Court)", "Chhatarpur",
  "Chhatrapati Sambhajinagar (Aurangabad)", "Chhindwara", "Chhota Udaipur", "Chikkaballapur", "Chikkamagaluru", "Chirang",
  "Chitradurga", "Chitrakoot", "Chittoor", "Chittorgarh", "Churachandpur", "Churu", "Coimbatore", "Cooch Behar", "Cuddalore",
  "Cuttack", "Dadra and Nagar Haveli (Silvassa)", "Dahod", "Dakshin Dinajpur", "Dakshina Kannada", "Daman", "Damoh", "Dang",
  "Dantewada", "Darbhanga", "Darjeeling", "Darrang", "Datia", "Dausa", "Davanagere", "Deeg", "Dehradun", "Deogarh", "Deoghar",
  "Deoria", "Devbhumi Dwarka", "Dewas", "Dhamtari", "Dhanbad", "Dhar", "Dharashiv (Osmanabad)", "Dharmapuri", "Dharwad",
  "Dhemaji", "Dhenkanal", "Dholpur", "Dhubri", "Dhule", "Dibrugarh", "Didwana-Kuchaman", "Dima Hasao", "Dimapur", "Dindigul",
  "Dindori", "Diu", "Doda", "Dumka", "Dungarpur", "Durg", "East Champaran", "East Delhi", "East Garo Hills", "East Godavari",
  "East Jaintia Hills", "East Khasi Hills", "East Siang", "East Singhbhum", "Ernakulam", "Erode", "Etah", "Etawah", "Faridabad",
  "Faridkot", "Farrukhabad", "Fatehabad", "Fatehgarh Sahib", "Fatehpur", "Fazilka", "Ferozepur", "Firozabad", "Gadag",
  "Gadchiroli", "Gajapati", "Ganderbal", "Gandhinagar", "Gangtok (East Sikkim)", "Ganjam", "Garhwa", "Gautam Buddh Nagar",
  "Gaya", "Ghaziabad", "Ghazipur", "Gir Somnath", "Giridih", "Goalpara", "Godda", "Golaghat", "Gonda", "Gondia", "Gopalganj",
  "Gorakhpur", "Gumla", "Guna", "Guntur", "Gurdaspur", "Gurugram", "Gwalior", "Gyalshing (West Sikkim)", "Hailakandi",
  "Hamirpur", "Hanumakonda", "Hanumangarh", "Hapur", "Harda", "Hardoi", "Haridwar", "Hassan", "Hathras", "Haveri", "Hazaribagh",
  "Hingoli", "Hisar", "Hojai", "Hooghly", "Hoshiarpur", "Howrah", "Hyderabad (City Civil Court)", "Idukki", "Imphal East",
  "Imphal West", "Indore", "Jabalpur", "Jagatsinghpur", "Jagtial", "Jaipur District", "Jaipur Metropolitan", "Jaisalmer",
  "Jajpur", "Jalandhar", "Jalaun", "Jalgaon", "Jalna", "Jalore", "Jalpaiguri", "Jammu", "Jamnagar", "Jamtara", "Jamui",
  "Jangaon", "Janjgir-Champa", "Jashpur", "Jaunpur", "Jehanabad", "Jhabua", "Jhajjar", "Jhalawar", "Jhansi", "Jhargram",
  "Jharsuguda", "Jhunjhunu", "Jind", "Jodhpur District", "Jodhpur Metropolitan", "Jogulamba Gadwal", "Jorhat", "Junagadh",
  "Kabirdham", "Kaimur", "Kaithal", "Kalaburagi", "Kalahandi", "Kalimpong", "Kallakurichi", "Kamareddy", "Kamrup",
  "Kamrup Metropolitan", "Kancheepuram", "Kandhamal", "Kangra", "Kanker", "Kannauj", "Kanniyakumari", "Kannur", "Kanpur Dehat",
  "Kanpur Nagar", "Kapurthala", "Karaikal", "Karauli", "Karbi Anglong", "Kargil", "Karimganj (Sribhumi)", "Karimnagar", "Karnal",
  "Karur", "Kasaragod", "Kasganj", "Kathua", "Katihar", "Katni", "Kaushambi", "Kendrapara", "Kendujhar", "Khagaria",
  "Khairthal-Tijara", "Khammam", "Khandwa", "Khargone", "Kheda", "Khordha", "Khunti", "Kinnaur", "Kiphire", "Kishanganj",
  "Kishtwar", "Kodagu", "Koderma", "Kohima", "Kokrajhar", "Kolar", "Kolasib", "Kolhapur", "Kolkata (City Civil Court)", "Kollam",
  "Kondagaon", "Koppal", "Koraput", "Korba", "Koriya", "Kota", "Kotputli-Behror", "Kottayam", "Kozhikode", "Krishna",
  "Krishnagiri", "Kulgam", "Kullu", "Kumuram Bheem Asifabad", "Kupwara", "Kurnool", "Kurukshetra", "Kushinagar", "Kutch",
  "Lakhimpur", "Lakhimpur Kheri", "Lakhisarai", "Lakshadweep (Kavaratti)", "Lalitpur", "Latehar", "Latur", "Lawngtlai", "Leh",
  "Lohardaga", "Lohit", "Longleng", "Lower Subansiri", "Lucknow", "Ludhiana", "Lunglei", "Madhepura", "Madhubani", "Madurai",
  "Mahabubabad", "Mahabubnagar", "Maharajganj", "Mahasamund", "Mahe", "Mahendragarh", "Mahisagar", "Mahoba", "Mainpuri",
  "Majuli", "Malappuram", "Malda", "Malerkotla", "Malkangiri", "Mamit", "Mancherial", "Mandi", "Mandla", "Mandsaur", "Mandya",
  "Mangan (North Sikkim)", "Mansa", "Mathura", "Mau", "Mayiladuthurai", "Mayurbhanj", "Medak", "Medchal-Malkajgiri", "Meerut",
  "Mehsana", "Mirzapur", "Moga", "Mokokchung", "Mon", "Moradabad", "Morbi", "Morena", "Morigaon", "Mulugu",
  "Mumbai City Civil and Sessions Court", "Mungeli", "Munger", "Murshidabad", "Muzaffarnagar", "Muzaffarpur", "Mysuru",
  "Nabarangpur", "Nadia", "Nagaon", "Nagapattinam", "Nagarkurnool", "Nagaur", "Nagpur", "Nainital", "Nalanda", "Nalbari",
  "Nalgonda", "Namakkal", "Namchi (South Sikkim)", "Nanded", "Nandurbar", "Narayanpet", "Narmada", "Narmadapuram (Hoshangabad)",
  "Narsinghpur", "Nashik", "Navsari", "Nawada", "Nayagarh", "Neemuch", "New Delhi", "Nilgiris", "Nirmal", "Nizamabad",
  "North 24 Parganas", "North Delhi", "North East Delhi", "North Goa", "North Tripura", "North West Delhi", "Nuapada", "Nuh",
  "Pakur", "Palakkad", "Palamu", "Palghar", "Pali", "Palwal", "Panchkula", "Panchmahal", "Panipat", "Panna",
  "Papum Pare (Yupia)", "Parbhani", "Paschim Bardhaman", "Paschim Medinipur", "Patan", "Pathanamthitta", "Pathankot", "Patiala",
  "Patna", "Pauri Garhwal", "Peddapalli", "Perambalur", "Peren", "Phalodi", "Phek", "Pilibhit", "Pithoragarh", "Poonch",
  "Porbandar", "Prakasam", "Pratapgarh", "Prayagraj", "Puducherry", "Pudukkottai", "Pulwama", "Pune", "Purba Bardhaman",
  "Purba Medinipur", "Puri", "Purnia", "Purulia", "Raebareli", "Raichur", "Raigad", "Raigarh", "Raipur", "Raisen",
  "Rajanna Sircilla", "Rajgarh", "Rajkot", "Rajnandgaon", "Rajouri", "Rajsamand", "Ramanagara", "Ramanathapuram", "Ramban",
  "Ramgarh", "Rampur", "Ranchi", "Rangareddy", "Ranipet", "Ratlam", "Ratnagiri", "Rayagada", "Reasi", "Rewa", "Rewari",
  "Ri Bhoi", "Rohtak", "Rohtas", "Rudraprayag", "Rupnagar", "Sabarkantha", "Sagar", "Saharanpur", "Saharsa", "Sahibganj",
  "Sahibzada Ajit Singh Nagar (Mohali)", "Salem", "Salumbar", "Samastipur", "Samba", "Sambalpur", "Sambhal", "Sangareddy",
  "Sangli", "Sangrur", "Sant Kabir Nagar", "Saran", "Satara", "Satna", "Sawai Madhopur", "Sehore", "Senapati", "Seoni",
  "Seraikela-Kharsawan", "Serchhip", "Shahdara", "Shahdol", "Shahid Bhagat Singh Nagar", "Shahjahanpur", "Shajapur", "Shamli",
  "Sheikhpura", "Sheohar", "Sheopur", "Shimla", "Shivamogga", "Shivpuri", "Shopian", "Shravasti", "Siaha", "Siddharthnagar",
  "Siddipet", "Sidhi", "Sikar", "Simdega", "Sindhudurg", "Singrauli", "Sirmaur", "Sirohi", "Sirsa", "Sitamarhi", "Sitapur",
  "Sivaganga", "Sivasagar", "Siwan", "Solan", "Solapur", "Sonbhadra", "Sonipat", "Sonitpur", "South 24 Parganas", "South Delhi",
  "South East Delhi", "South Garo Hills", "South Goa", "South Salmara-Mankachar", "South Tripura", "South West Delhi",
  "Sri Ganganagar", "Sri Muktsar Sahib", "Sri Potti Sriramulu Nellore", "Srikakulam", "Srinagar", "Subarnapur", "Sultanpur",
  "Sundargarh", "Supaul", "Surajpur", "Surat", "Surendranagar", "Surguja", "Suryapet", "Tamenglong", "Tapi", "Tarn Taran",
  "Tehri Garhwal", "Tenkasi", "Thane", "Thanjavur", "Theni", "Thiruvananthapuram", "Thoothukudi", "Thoubal", "Thrissur",
  "Tikamgarh", "Tinsukia", "Tirap", "Tiruchirappalli", "Tirunelveli", "Tirupathur", "Tiruppur", "Tiruvallur", "Tiruvannamalai",
  "Tiruvarur", "Tonk", "Tuensang", "Tumakuru", "Udaipur", "Udalguri", "Udham Singh Nagar", "Udhampur", "Udupi", "Ujjain",
  "Ukhrul", "Umaria", "Una", "Unnao", "Uttar Dinajpur", "Uttara Kannada", "Uttarkashi", "Vadodara", "Vaishali", "Valsad",
  "Varanasi", "Vellore", "Vidisha", "Vijayapura", "Vikarabad", "Viluppuram", "Virudhunagar", "Visakhapatnam", "Vizianagaram",
  "Wanaparthy", "Warangal", "Wardha", "Washim", "Wayanad", "West Champaran", "West Delhi", "West Garo Hills", "West Godavari",
  "West Jaintia Hills", "West Kameng", "West Karbi Anglong", "West Khasi Hills", "West Singhbhum", "West Tripura", "Wokha",
  "YSR Kadapa", "Yadgir", "Yamunanagar", "Yanam", "Yavatmal", "Zunheboto",
];

/** State codes that begin an eCourts CNR (first two letters). */
const CNR_STATES: Record<string, string> = {
  AN: "Andaman & Nicobar", AP: "Andhra Pradesh", AR: "Arunachal Pradesh", AS: "Assam", BR: "Bihar", CH: "Chandigarh",
  CG: "Chhattisgarh", DD: "Daman & Diu", DL: "Delhi", DN: "Dadra & Nagar Haveli", GA: "Goa", GJ: "Gujarat", HP: "Himachal Pradesh",
  HR: "Haryana", JH: "Jharkhand", JK: "Jammu & Kashmir", KA: "Karnataka", KL: "Kerala", LA: "Ladakh", LD: "Lakshadweep",
  MH: "Maharashtra", ML: "Meghalaya", MN: "Manipur", MP: "Madhya Pradesh", MZ: "Mizoram", NL: "Nagaland", OD: "Odisha", OR: "Odisha",
  PB: "Punjab", PY: "Puducherry", RJ: "Rajasthan", SK: "Sikkim", TN: "Tamil Nadu", TR: "Tripura", TS: "Telangana", UK: "Uttarakhand",
  UP: "Uttar Pradesh", WB: "West Bengal",
};

/** Every State and Union Territory, by name. */
export const STATES = [...new Set(Object.values(CNR_STATES))].sort();

/** What a CNR says by itself: UPJS010067862026 = state UP, establishment UPJS01, case 6786 of 2026. */
export function readCnr(raw: string | null | undefined): { state: string; establishment: string; serial: string; year: string } | null {
  const m = (raw ?? "").replace(/[\s-]/g, "").toUpperCase().match(/^([A-Z]{2})([A-Z]{2})(\d{2})(\d{6})(\d{4})$/);
  if (!m) return null;
  return { state: CNR_STATES[m[1]] ?? m[1], establishment: m[1] + m[2] + m[3], serial: String(Number(m[4])), year: m[5] };
}

/** Case status on eCourts, kept apart from the chamber's own working stage. */
export const CASE_STATUSES = ["Pending", "Disposed"];
export const DISPOSAL_NATURES = ["Allowed", "Dismissed", "Partly allowed", "Decreed", "Decreed in part", "Dismissed in default",
  "Withdrawn", "Compromised / settled", "Convicted", "Acquitted", "Discharged", "Abated", "Transferred", "Disposed of"];
export const CLIENT_SIDES = ["Petitioner / Plaintiff / Complainant", "Respondent / Defendant / Accused", "Intervener / Other"];
/** Stages eCourts prints for district matters: suggestions only, the advocate can type the court's own words. */
export const ECOURTS_STAGES = ["Appearance", "Steps", "Notice", "Summons", "Written statement", "Framing of issues", "Charge",
  "Evidence", "Prosecution evidence", "Defence evidence", "Statement u/s 351 BNSS", "Arguments", "Final arguments", "Order",
  "Judgment", "Misc. / Interim application", "Bail hearing", "Execution", "Admission", "Hearing"];

/** Fields of the eCourts case-status page, kept in a matter's details. */
export type EcourtsFields = {
  ecourts_case_type?: string; filing_no?: string; filing_date?: string; registration_date?: string; first_hearing?: string;
  ecourts_stage?: string; case_status?: string; decision_date?: string; disposal_nature?: string;
  petitioner?: string; petitioner_advocate?: string; respondent?: string; respondent_advocate?: string; client_side?: string;
  fir_no?: string; fir_year?: string; police_station?: string; acts_sections?: string;
};

const MONTHS = ["january", "february", "march", "april", "may", "june", "july", "august", "september", "october", "november", "december"];

/** "14-10-2026", "14/10/2026" or "14th October 2026" -> "2026-10-14". */
export function isoDate(s: string | undefined): string | undefined {
  if (!s) return undefined;
  let m = s.match(/(\d{1,2})[-/.](\d{1,2})[-/.](\d{4})/);
  if (m) return `${m[3]}-${m[2].padStart(2, "0")}-${m[1].padStart(2, "0")}`;
  m = s.match(/(\d{1,2})(?:st|nd|rd|th)?\s+([A-Za-z]+)\s*,?\s*(\d{4})/);
  if (m) {
    const mo = MONTHS.findIndex((x) => x.startsWith(m![2].toLowerCase().slice(0, 3)));
    if (mo >= 0) return `${m[3]}-${String(mo + 1).padStart(2, "0")}-${m[1].padStart(2, "0")}`;
  }
  return undefined;
}

const LABELS: [RegExp, string][] = [
  [/^case\s*type$/i, "case_type"], [/^filing\s*(?:number|no\.?)$/i, "filing_no"], [/^filing\s*date$/i, "filing_date"],
  [/^registration\s*(?:number|no\.?)$/i, "registration_no"], [/^registration\s*date$/i, "registration_date"],
  [/^cnr\s*(?:number|no\.?)?$/i, "cnr"], [/^first\s*hearing\s*date$/i, "first_hearing"],
  [/^next\s*(?:hearing\s*)?date$/i, "next_hearing"], [/^(?:case\s*stage|stage\s*of\s*case)$/i, "stage"],
  [/^case\s*status$/i, "case_status"], [/^decision\s*date$/i, "decision_date"], [/^nature\s*of\s*disposal$/i, "disposal_nature"],
  [/^court\s*(?:number\s*and\s*judge|no\.?\s*and\s*judge)$/i, "bench"], [/^petitioner\s*and\s*advocate$/i, "petitioner"],
  [/^respondent\s*and\s*advocate$/i, "respondent"], [/^under\s*act\(?s?\)?$/i, "acts"], [/^under\s*section\(?s?\)?$/i, "sections"],
  [/^police\s*station$/i, "police_station"], [/^fir\s*(?:number|no\.?)$/i, "fir_no"], [/^year$/i, "fir_year"],
];

/** Headings of the eCourts page that are not fields. */
const SECTIONS = /^(case details|case status|acts|fir details|case history|interim orders?|orders?|final orders?|subordinate court information|transfer details|ia status|processes|category details|document details|objections?)$/i;

/** Reads the text of an eCourts case-status page, as copied from the browser, into form fields. Nothing is fetched. */
export function parseEcourts(text: string): Record<string, string> {
  const rows = text.replace(/\r/g, "").split("\n").filter((l) => l.trim());
  const lines = rows.map((l) => l.replace(/\s+/g, " ").trim());
  const raw: Record<string, string[]> = {};
  let key: string | null = null;
  for (const row of rows) {
    // "Label : value", "Label<TAB>value", or a label alone with its value on the next lines
    const parts = row.split(/\s*:\s*|\t+/).map((p) => p.replace(/\s+/g, " ").trim());
    const m = LABELS.find(([re]) => re.test(parts[0]));
    if (m) {
      key = m[1];
      const rest = parts.slice(1).filter(Boolean).join(": ");
      raw[key] = rest ? [rest] : [];
      continue;
    }
    if (SECTIONS.test(parts[0])) { key = null; continue; }  // a heading of the page ends the block above it
    if (key && raw[key].length < 8) raw[key].push(parts.join(" ").trim());
  }
  // Rows copied without separators: "Filing Number 2874/2026 Filing Date: 14-10-2026"
  const flat = lines.join("\n");
  const grab = (re: RegExp) => flat.match(re)?.[1]?.trim();
  const out: Record<string, string> = {};
  const first = (k: string) => raw[k]?.[0];
  const set = (k: string, v: string | undefined) => { if (v) out[k] = v; };

  set("case_type", first("case_type") ?? grab(/Case\s*Type[ \t]*:?[ \t]*([^\n]+?)(?:\s+Filing|\n|$)/i));
  set("filing_no", (first("filing_no") ?? grab(/Filing\s*(?:Number|No\.?)[ \t]*:?[ \t]*([\w/.-]+)/i))?.match(/[\w/.-]+/)?.[0]);
  set("filing_date", isoDate(first("filing_date") ?? grab(/Filing\s*Date[ \t]*:?[ \t]*([^\n]+)/i)));
  set("registration_no", (first("registration_no") ?? grab(/Registration\s*(?:Number|No\.?)[ \t]*:?[ \t]*([\w/.-]+)/i))?.match(/[\w/.-]+/)?.[0]);
  set("registration_date", isoDate(first("registration_date") ?? grab(/Registration\s*Date[ \t]*:?[ \t]*([^\n]+)/i)));
  set("cnr", (first("cnr") ?? grab(/CNR\s*(?:Number|No\.?)?[ \t]*:?[ \t]*([A-Z]{4}\d{12})/i))?.match(/[A-Z]{4}\d{12}/i)?.[0]?.toUpperCase());
  set("first_hearing", isoDate(first("first_hearing") ?? grab(/First\s*Hearing\s*Date[ \t]*:?[ \t]*([^\n]+)/i)));
  set("next_hearing", isoDate(first("next_hearing") ?? grab(/Next\s*(?:Hearing\s*)?Date[ \t]*:?[ \t]*([^\n]+)/i)));
  set("decision_date", isoDate(first("decision_date") ?? grab(/Decision\s*Date[ \t]*:?[ \t]*([^\n]+)/i)));
  set("stage", first("stage") ?? grab(/(?:Case\s*Stage|Stage\s*of\s*Case)[ \t]*:?[ \t]*([^\n]+)/i));
  set("case_status", first("case_status") ?? grab(/Case\s*Status[ \t]*:?[ \t]*([^\n]+)/i));
  set("disposal_nature", first("disposal_nature") ?? grab(/Nature\s*of\s*Disposal[ \t]*:?[ \t]*([^\n]+)/i));
  set("bench", first("bench") ?? grab(/Court\s*Number\s*and\s*Judge[ \t]*:?[ \t]*([^\n]+)/i));
  set("police_station", first("police_station"));
  set("fir_no", first("fir_no"));
  set("fir_year", first("fir_year")?.match(/\d{4}/)?.[0]);
  const acts = [first("acts"), raw.sections?.length ? `s. ${raw.sections.join(", ")}` : undefined].filter(Boolean).join(" ");
  set("acts_sections", acts || undefined);
  // "1) Ram Kumar  Advocate- S. K. Verma" over one or more lines
  for (const side of ["petitioner", "respondent"] as const) {
    const block = (raw[side] ?? []).join(" ");
    if (!block) continue;
    const adv = block.match(/Advocate\s*[-:–]\s*(.+?)(?=\s+\d+\)|$)/i)?.[1]?.trim();
    const name = block.replace(/Advocate\s*[-:–].*$/i, "").replace(/^\s*1\)\s*/, "").replace(/\s+\d+\).*$/, "").trim();
    set(side, name);
    set(`${side}_advocate`, adv);
  }
  if (out.case_status) out.case_status = /dispos/i.test(out.case_status) ? "Disposed" : "Pending";
  else if (out.decision_date || out.disposal_nature) out.case_status = "Disposed";
  return out;
}

const escapeRe = (s: string) => s.replace(/[.*+?^${}()|[\]\\]/g, "\\$&");

/** The tribunal a matter's court name points to ("NCLT Mumbai Bench" -> "NCLT"), among the names a page lists. */
export function tribunalOf(court: string | null | undefined, names: string[]): string | undefined {
  const c = (court || "").toLowerCase();
  const has = (re: RegExp) => names.find((n) => re.test(n));
  if (/consumer|cdrc|ncdrc/.test(c)) return has(/^Consumer/);
  if (/debts? recovery appellate|\bdrat\b/.test(c)) return has(/^DRAT$/);
  if (/sarfaesi|debts? recovery|\bdrt\b/.test(c)) return has(/^DRT$/);
  if (/\brera\b|real estate/.test(c)) return /appellate/.test(c) ? has(/^RERA Appellate/) : has(/^RERA$/);
  if (/\bgst|goods and services tax/.test(c)) return has(/GST/);
  if (/railway claims/.test(c)) return has(/Railway/);
  if (/motor accident|\bmact\b/.test(c)) return has(/Motor/);
  if (/nclat|company law appellate/.test(c)) return has(/^NCLAT$/);
  if (/nclt|company law tribunal/.test(c)) return has(/^NCLT$/);
  return names.find((n) => new RegExp(`\\b${escapeRe(n.toLowerCase())}\\b`).test(c));
}

/** The State a matter is in: from its CNR, else a State named in the court's name or place ("High Court of Gujarat"). */
export function matterState(c: { cnr?: string | null; court_name?: string | null; court_place?: string | null }): string | undefined {
  const fromCnr = readCnr(c.cnr)?.state;
  if (fromCnr) return fromCnr;
  const byDistrict = stateOfDistrict(c.court_place);  // a district court's place: "Lucknow" -> Uttar Pradesh
  if (byDistrict && CNR_STATES[byDistrict]) return CNR_STATES[byDistrict];
  const text = `${c.court_name ?? ""} ${c.court_place ?? ""}`.toLowerCase();
  if (/\bbombay\b/.test(text)) return "Maharashtra";
  if (/punjab\s*(&|and)\s*haryana/.test(text)) return undefined;  // one High Court for two States
  return Object.values(CNR_STATES).find((s) => new RegExp(`\\b${escapeRe(s.toLowerCase())}\\b`).test(text));
}
