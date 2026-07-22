import { useState, FormEvent, useEffect } from 'react';
import { X } from 'lucide-react';
import { useQuery } from '@tanstack/react-query';
import toast from 'react-hot-toast';
import { appointmentsApi, patientsApi, doctorsApi } from '../services/api';
import { Appointment, Patient, Doctor } from '../types';

const APPOINTMENT_TYPES = [
  'Kontroll i Përgjithshëm', 'Pastrim Dhëmbësh', 'Mbushje', 'Heqje Dhëmbi',
  'Trajtim Kanali', 'Kurorë', 'Zbardhim', 'Ortodontik', 'Radiografi',
  'Konsultim', 'Urgjencë', 'Tjetër',
];

interface Props {
  appointment: Appointment | null;
  onClose: () => void;
  onSuccess: () => void;
}

export default function AppointmentModal({ appointment, onClose, onSuccess }: Props) {
  const isEdit = !!appointment;
  const [loading, setLoading] = useState(false);
  const [slots, setSlots] = useState<string[]>([]);

  const formatLocal = (dt: string) => {
    const d = new Date(dt);
    const pad = (n: number) => String(n).padStart(2, '0');
    return `${d.getFullYear()}-${pad(d.getMonth()+1)}-${pad(d.getDate())}T${pad(d.getHours())}:${pad(d.getMinutes())}`;
  };

  const [form, setForm] = useState({
    patient_id: appointment?.patient_id?.toString() ?? '',
    doctor_id: appointment?.doctor_id?.toString() ?? '',
    appointment_datetime: appointment ? formatLocal(appointment.appointment_datetime) : '',
    duration_minutes: appointment?.duration_minutes?.toString() ?? '30',
    appointment_type: appointment?.appointment_type ?? 'Kontroll i Përgjithshëm',
    reason: appointment?.reason ?? '',
    notes: appointment?.notes ?? '',
  });

  const { data: patients = [] } = useQuery<Patient[]>({
    queryKey: ['patients'],
    queryFn: () => patientsApi.list().then(r => r.data),
  });

  const { data: doctors = [] } = useQuery<Doctor[]>({
    queryKey: ['doctors'],
    queryFn: () => doctorsApi.list().then(r => r.data),
  });

  const set = (field: string) => (e: React.ChangeEvent<HTMLInputElement | HTMLTextAreaElement | HTMLSelectElement>) =>
    setForm(f => ({ ...f, [field]: e.target.value }));

  useEffect(() => {
    if (form.doctor_id && form.appointment_datetime) {
      const date = form.appointment_datetime.split('T')[0];
      if (date) {
        doctorsApi.availability(Number(form.doctor_id), date)
          .then(r => setSlots(r.data.slots || []))
          .catch(() => setSlots([]));
      }
    }
  }, [form.doctor_id, form.appointment_datetime?.split('T')[0]]);

  const handleSubmit = async (e: FormEvent) => {
    e.preventDefault();
    setLoading(true);
    try {
      const payload = {
        ...form,
        patient_id: Number(form.patient_id),
        doctor_id: Number(form.doctor_id),
        duration_minutes: Number(form.duration_minutes),
        appointment_datetime: new Date(form.appointment_datetime).toISOString(),
      };
      if (isEdit) {
        await appointmentsApi.update(appointment.id, payload);
        toast.success('Termini u përditësua');
      } else {
        await appointmentsApi.create(payload);
        toast.success('Termini u caktua me sukses! Email konfirmimi u dërgua.');
      }
      onSuccess();
    } catch (err: any) {
      toast.error(err.response?.data?.detail || 'Gabim gjatë ruajtjes');
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="fixed inset-0 z-50 flex items-center justify-center p-4 bg-black/50">
      <div className="bg-white rounded-2xl shadow-xl w-full max-w-lg max-h-[90vh] overflow-y-auto">
        <div className="flex items-center justify-between p-6 border-b border-gray-100 sticky top-0 bg-white">
          <h2 className="text-lg font-semibold text-gray-800">
            {isEdit ? 'Ndrysho Terminin' : 'Termin i Ri'}
          </h2>
          <button onClick={onClose}><X className="w-5 h-5 text-gray-400" /></button>
        </div>
        <form onSubmit={handleSubmit} className="p-6 space-y-4">
          <div>
            <label className="block text-sm font-medium text-gray-700 mb-1">Pacienti *</label>
            <select value={form.patient_id} onChange={set('patient_id')} required
              className="w-full px-3 py-2 border border-gray-300 rounded-lg text-sm focus:ring-2 focus:ring-primary-500 outline-none">
              <option value="">— Zgjidh pacientin —</option>
              {patients.map(p => <option key={p.id} value={p.id}>{p.full_name} - {p.phone}</option>)}
            </select>
          </div>
          <div>
            <label className="block text-sm font-medium text-gray-700 mb-1">Mjeku *</label>
            <select value={form.doctor_id} onChange={set('doctor_id')} required
              className="w-full px-3 py-2 border border-gray-300 rounded-lg text-sm focus:ring-2 focus:ring-primary-500 outline-none">
              <option value="">— Zgjidh mjekun —</option>
              {doctors.map(d => <option key={d.id} value={d.id}>{d.full_name} - {d.specialization}</option>)}
            </select>
          </div>
          <div>
            <label className="block text-sm font-medium text-gray-700 mb-1">Data & Ora *</label>
            <input type="datetime-local" value={form.appointment_datetime} onChange={set('appointment_datetime')} required
              className="w-full px-3 py-2 border border-gray-300 rounded-lg text-sm focus:ring-2 focus:ring-primary-500 outline-none" />
            {slots.length > 0 && (
              <div className="mt-2">
                <p className="text-xs text-gray-500 mb-1">Orë të lira për këtë ditë:</p>
                <div className="flex flex-wrap gap-1">
                  {slots.map(s => (
                    <button key={s} type="button"
                      onClick={() => {
                        const date = form.appointment_datetime.split('T')[0];
                        setForm(f => ({ ...f, appointment_datetime: `${date}T${s}` }));
                      }}
                      className="px-2 py-0.5 bg-primary-50 text-primary-700 rounded text-xs hover:bg-primary-100 border border-primary-200">
                      {s}
                    </button>
                  ))}
                </div>
              </div>
            )}
          </div>
          <div className="grid grid-cols-2 gap-4">
            <div>
              <label className="block text-sm font-medium text-gray-700 mb-1">Lloji i Trajtimit</label>
              <select value={form.appointment_type} onChange={set('appointment_type')}
                className="w-full px-3 py-2 border border-gray-300 rounded-lg text-sm focus:ring-2 focus:ring-primary-500 outline-none">
                {APPOINTMENT_TYPES.map(t => <option key={t} value={t}>{t}</option>)}
              </select>
            </div>
            <div>
              <label className="block text-sm font-medium text-gray-700 mb-1">Kohëzgjatja (min)</label>
              <input type="number" value={form.duration_minutes} onChange={set('duration_minutes')} min="15" step="15"
                className="w-full px-3 py-2 border border-gray-300 rounded-lg text-sm focus:ring-2 focus:ring-primary-500 outline-none" />
            </div>
          </div>
          <div>
            <label className="block text-sm font-medium text-gray-700 mb-1">Arsyeja e Vizitës</label>
            <input value={form.reason} onChange={set('reason')}
              className="w-full px-3 py-2 border border-gray-300 rounded-lg text-sm focus:ring-2 focus:ring-primary-500 outline-none" />
          </div>
          <div>
            <label className="block text-sm font-medium text-gray-700 mb-1">Shënime</label>
            <textarea value={form.notes} onChange={set('notes')} rows={2}
              className="w-full px-3 py-2 border border-gray-300 rounded-lg text-sm focus:ring-2 focus:ring-primary-500 outline-none resize-none" />
          </div>
          <div className="flex gap-3 pt-2">
            <button type="button" onClick={onClose}
              className="flex-1 px-4 py-2.5 border border-gray-300 text-gray-700 rounded-lg text-sm font-medium hover:bg-gray-50">
              Anulo
            </button>
            <button type="submit" disabled={loading}
              className="flex-1 bg-primary-600 hover:bg-primary-700 disabled:bg-primary-400 text-white px-4 py-2.5 rounded-lg text-sm font-medium">
              {loading ? 'Duke ruajtur...' : isEdit ? 'Ruaj Ndryshimet' : 'Cakto Terminin'}
            </button>
          </div>
        </form>
      </div>
    </div>
  );
}
