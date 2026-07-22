export interface User {
  id: number;
  email: string;
  full_name: string;
  role: 'admin' | 'doctor' | 'receptionist';
  is_active: boolean;
}

export interface Patient {
  id: number;
  first_name: string;
  last_name: string;
  full_name: string;
  email?: string;
  phone: string;
  date_of_birth?: string;
  gender?: 'male' | 'female' | 'other';
  blood_type?: string;
  address?: string;
  city?: string;
  allergies?: string;
  notes?: string;
  emergency_contact_name?: string;
  emergency_contact_phone?: string;
  is_active: number;
  created_at: string;
  updated_at: string;
}

export interface Doctor {
  id: number;
  first_name: string;
  last_name: string;
  full_name: string;
  email: string;
  phone?: string;
  specialization: string;
  license_number?: string;
  bio?: string;
  working_hours?: Record<string, { start: string; end: string }>;
  available_days?: string[];
  appointment_duration_minutes: number;
  is_active: boolean;
  created_at: string;
}

export type AppointmentStatus = 'scheduled' | 'confirmed' | 'completed' | 'cancelled' | 'no_show';
export type AppointmentType =
  | 'Kontroll i Përgjithshëm'
  | 'Pastrim Dhëmbësh'
  | 'Mbushje'
  | 'Heqje Dhëmbi'
  | 'Trajtim Kanali'
  | 'Kurorë'
  | 'Zbardhim'
  | 'Ortodontik'
  | 'Radiografi'
  | 'Konsultim'
  | 'Urgjencë'
  | 'Tjetër';

export interface Appointment {
  id: number;
  patient_id: number;
  doctor_id: number;
  appointment_datetime: string;
  duration_minutes: number;
  appointment_type: AppointmentType;
  status: AppointmentStatus;
  reason?: string;
  notes?: string;
  treatment_notes?: string;
  reminder_sent: boolean;
  created_at: string;
  updated_at: string;
  patient?: Pick<Patient, 'id' | 'first_name' | 'last_name' | 'phone' | 'email'>;
  doctor?: Pick<Doctor, 'id' | 'first_name' | 'last_name' | 'specialization'>;
}

export interface MedicalRecord {
  id: number;
  patient_id: number;
  doctor_id?: number;
  appointment_id?: number;
  record_type: string;
  title: string;
  description?: string;
  diagnosis?: string;
  treatment?: string;
  prescription?: string;
  tooth_chart?: Record<string, string>;
  cost?: number;
  is_paid: number;
  record_date: string;
  created_at: string;
}

export interface Stats {
  total_patients: number;
  today_appointments: number;
  week_appointments: number;
  pending_appointments: number;
}

export interface ChatMessage {
  role: 'user' | 'assistant';
  content: string;
}

export type CallSessionStatus = 'in_progress' | 'completed' | 'escalated' | 'failed';

export interface CallTranscriptTurn {
  role: 'user' | 'assistant' | 'system';
  content: string;
}

export interface CallSession {
  id: number;
  call_sid: string;
  phone_number: string;
  patient_id?: number;
  patient_name?: string;
  status: CallSessionStatus;
  turns: number;
  created_appointment_id?: number;
  created_at: string;
  transcript?: CallTranscriptTurn[];
}
