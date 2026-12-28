/** Lists used by the sign-up form and the account page, so both always offer the same choices. */

// State Bar Councils under s. 3(1) Advocates Act, 1961. Manipur, Meghalaya and Tripura have their own Bar Councils since the
// North Eastern Areas (Reorganisation) and Other Related Laws (Amendment) Act, 2012; Sikkim is with the Guwahati Bar Council.
export const BAR_COUNCILS = [
  "Andhra Pradesh", "Assam, Nagaland, Mizoram, Arunachal Pradesh & Sikkim", "Bihar", "Chhattisgarh", "Delhi",
  "Gujarat", "Himachal Pradesh", "Jammu & Kashmir and Ladakh", "Jharkhand", "Karnataka", "Kerala", "Madhya Pradesh",
  "Maharashtra & Goa", "Manipur", "Meghalaya", "Odisha", "Punjab & Haryana", "Rajasthan", "Tamil Nadu & Puducherry", "Telangana",
  "Tripura", "Uttar Pradesh", "Uttarakhand", "West Bengal",
];
export const PRACTICE = ["Constitutional", "Civil", "Criminal", "Service", "Tax", "Arbitration", "Corporate & Commercial", "Land & Property",
  "Family", "Environment", "Intellectual Property", "Consumer"];
export const COURTS = ["Supreme Court", "High Court", "District Courts", "Tribunals (NCLT/NGT/ITAT…)"];
export const COURSES = ["BA LLB (5 yr)", "BBA LLB (5 yr)", "LLB (3 yr)", "LLM", "PhD"];

/** Same rule as the server. */
export function enrolmentYearError(y: string | undefined): string | null {
  if (!y) return null;
  const n = Number(y), now = new Date().getFullYear();
  return /^\d{4}$/.test(y) && n >= 1950 && n <= now ? null : `Year of enrolment must be between 1950 and ${now}.`;
}

export interface Proof { filename: string; uploaded_at: string }
