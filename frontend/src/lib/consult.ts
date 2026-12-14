export interface AdvocateOptions {
  court_levels: string[]; high_courts: string[]; tribunals: string[]; practice_areas: string[]; languages: string[];
  consult_modes: Record<string, string>; designations: string[]; disclaimer?: string;
}

export interface AdvocateCard {
  slug: string; display_name: string; designation: string; qualifications: string; about: string;
  practice_areas: string[]; court_levels: string[]; high_courts: string[]; tribunals: string[]; languages: string[];
  city: string; state: string; chamber_address: string; public_email: string; public_phone: string;
  accepts_consults: boolean; consult_modes: string[]; bar_enrolment_no: string | null; state_bar_council: string | null;
  enrolment_year: string | null; aor_code: string | null; verified: boolean; updated_at: string | null; disclaimer?: string;
}

export interface MyProfile extends AdvocateCard { published: boolean; payment_upi: string; payment_link: string; declaration_at: string | null }

export type ConsultStatus = "requested" | "accepted" | "paid" | "completed" | "declined" | "cancelled" | "engaged";

export interface Consult {
  id: number; role: "advocate" | "client"; status: ConsultStatus; subject: string; court_level: string; city: string;
  preferred_mode: string; preferred_time: string; fee_inr: number | null; scheduled_at: string | null; created_at: string; updated_at: string;
  matter_id: number | null; handover_proposed: boolean; client_paid: boolean; payment_confirmed: boolean;
  advocate: { name: string; slug: string | null; phone?: string | null; email?: string | null };
  client: { name: string; phone?: string | null; email?: string | null };
  description?: string; other_party?: string; meeting_link?: string; advocate_note?: string; payment_ref?: string;
  payment?: { upi: string; link: string };
  messages?: { id: number; mine: boolean; text: string; created_at: string }[];
  documents?: { share_id: number; document_id: number; filename: string; pages: number; shared_at: string }[];
}

export const STATUS_LABEL: Record<ConsultStatus, string> = {
  requested: "Waiting for the advocate", accepted: "Accepted", paid: "Fee paid", completed: "Completed",
  declined: "Declined", cancelled: "Cancelled", engaged: "Case handed over",
};

export const STATUS_TONE: Record<ConsultStatus, "neutral" | "brand" | "good" | "warn" | "bad" | "accent"> = {
  requested: "warn", accepted: "brand", paid: "good", completed: "neutral", declined: "bad", cancelled: "neutral", engaged: "accent",
};

export const courtsLine = (a: Pick<AdvocateCard, "court_levels" | "high_courts" | "tribunals">) =>
  [...a.court_levels.filter((c) => c !== "High Court" || !a.high_courts.length),
    ...a.high_courts.map((h) => `${h} High Court`), ...a.tribunals].join(" · ");
