import { useState, FormEvent } from 'react';
import { X } from 'lucide-react';
import toast from 'react-hot-toast';
import { doctorsApi } from '../services/api';
import { Doctor } from '../types';

const DAYS = [
  { value: 'monday', label: 'E Hënë' },
  { value: 'tuesday', label: 'E Martë' },
  { value: 'wednesday', label: 'E Mërkurë' },
  { value: 'thursday', label: 'E Enjte' },
  { value: 'friday', label: 'E Premte' },
  { value: 'saturday', label: 'E Shtunë' },
];

interface Props {
  doctor: Doctor | null;
  onClose: () => void;
  onSuccess: () => void;
}

export default function DoctorModal({ doctor, onClose, onSuccess }: Props) {
  const isEdit = !!doctor;
  const [loading, setLoading] = useState(false);
  const [form, setForm] = useState({
    first_name: doctor?.first_name ?? '',
    last_name: doctor?.last_name ?? '',
    email: doctor?.email ?? '',
    phone: doctor?.phone ?? '',
    specialization: doctor?.specialization ?? 'Dentist i Përgjithshëm',
    bio: doctor?.bio ?? '',
    appointment_duration_minutes: doctor?.appointment_duration_minutes?.toString() ?? '30',
    available_days: doctor?.available_days ?? [],
    working_hours: doctor?.working_hours ?? {},
  });

  const set = (field: string) => (e: React.ChangeEvent<HTMLInputElement | HTMLTextAreaElement | HTMLSelectElement>) =>
    setForm(f => ({ ...f, [field]: e.target.value }));

  const toggleDay = (day: string) => {
    setForm(f => ({
      ...f,
      available_days: f.available_days.includes(day)
        ? f.available_days.filter(d => d !== day)
        : [...f.available_days, day],
    }));
  };

  const handleSubmit = async (e: FormEvent) => {
    e.preventDefault();
    setLoading(true);
    try {
      const payload = { ...form, appointment_duration_minutes: Number(form.appointment_duration_minutes) };
      if (isEdit) {
        await doctorsApi.update(doctor.id, payload);
        toast.success('Mjeku u përditësua');
      } else {
        await doctorsApi.create(payload);
        toast.success('Mjeku u shtua me sukses');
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
          <h2 className="text-lg font-semibold">{isEdit ? 'Ndrysho Mjekun' : 'Mjek i Ri'}</h2>
          <button onClick={onClose}><X className="w-5 h-5 text-gray-400" /></button>
        </div>
        <form onSubmit={handleSubmit} className="p-6 space-y-4">
          <div className="grid grid-cols-2 gap-4">
            <div>
              <label className="block text-sm font-medium text-gray-700 mb-1">Emri *</label>
              <input value={form.first_name} onChange={set('first_name')} required
                className="w-full px-3 py-2 border border-gray-300 rounded-lg text-sm focus:ring-2 focus:ring-primary-500 outline-none" />
            </div>
            <div>
              <label className="block text-sm font-medium text-gray-700 mb-1">Mbiemri *</label>
              <input value={form.last_name} onChange={set('last_name')} required
                className="w-full px-3 py-2 border border-gray-300 rounded-lg text-sm focus:ring-2 focus:ring-primary-500 outline-none" />
            </div>
          </div>
          <div>
            <label className="block text-sm font-medium text-gray-700 mb-1">Email *</label>
            <input type="email" value={form.email} onChange={set('email')} required
              className="w-full px-3 py-2 border border-gray-300 rounded-lg text-sm focus:ring-2 focus:ring-primary-500 outline-none" />
          </div>
          <div className="grid grid-cols-2 gap-4">
            <div>
              <label className="block text-sm font-medium text-gray-700 mb-1">Telefoni</label>
              <input value={form.phone} onChange={set('phone')}
                className="w-full px-3 py-2 border border-gray-300 rounded-lg text-sm focus:ring-2 focus:ring-primary-500 outline-none" />
            </div>
            <div>
              <label className="block text-sm font-medium text-gray-700 mb-1">Kohëzgjatja (min)</label>
              <input type="number" value={form.appointment_duration_minutes} onChange={set('appointment_duration_minutes')} min="15" step="15"
                className="w-full px-3 py-2 border border-gray-300 rounded-lg text-sm focus:ring-2 focus:ring-primary-500 outline-none" />
            </div>
          </div>
          <div>
            <label className="block text-sm font-medium text-gray-700 mb-1">Specializimi *</label>
            <input value={form.specialization} onChange={set('specialization')} required
              className="w-full px-3 py-2 border border-gray-300 rounded-lg text-sm focus:ring-2 focus:ring-primary-500 outline-none" />
          </div>
          <div>
            <label className="block text-sm font-medium text-gray-700 mb-2">Ditët e Punës</label>
            <div className="flex flex-wrap gap-2">
              {DAYS.map(d => (
                <button key={d.value} type="button" onClick={() => toggleDay(d.value)}
                  className={`px-3 py-1.5 rounded-lg text-sm font-medium border transition-colors ${
                    form.available_days.includes(d.value)
                      ? 'bg-primary-600 text-white border-primary-600'
                      : 'border-gray-200 text-gray-600 hover:bg-gray-50'
                  }`}>
                  {d.label}
                </button>
              ))}
            </div>
          </div>
          <div>
            <label className="block text-sm font-medium text-gray-700 mb-1">Bio</label>
            <textarea value={form.bio} onChange={set('bio')} rows={3}
              className="w-full px-3 py-2 border border-gray-300 rounded-lg text-sm focus:ring-2 focus:ring-primary-500 outline-none resize-none" />
          </div>
          <div className="flex gap-3 pt-2">
            <button type="button" onClick={onClose}
              className="flex-1 px-4 py-2.5 border border-gray-300 text-gray-700 rounded-lg text-sm font-medium hover:bg-gray-50">
              Anulo
            </button>
            <button type="submit" disabled={loading}
              className="flex-1 bg-primary-600 hover:bg-primary-700 disabled:bg-primary-400 text-white px-4 py-2.5 rounded-lg text-sm font-medium">
              {loading ? 'Duke ruajtur...' : isEdit ? 'Ruaj' : 'Shto Mjekun'}
            </button>
          </div>
        </form>
      </div>
    </div>
  );
}
