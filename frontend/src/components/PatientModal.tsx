import { useState, FormEvent } from 'react';
import { X } from 'lucide-react';
import toast from 'react-hot-toast';
import { patientsApi } from '../services/api';
import { Patient } from '../types';

interface Props {
  patient: Patient | null;
  onClose: () => void;
  onSuccess: () => void;
}

export default function PatientModal({ patient, onClose, onSuccess }: Props) {
  const isEdit = !!patient;
  const [loading, setLoading] = useState(false);
  const [form, setForm] = useState({
    first_name: patient?.first_name ?? '',
    last_name: patient?.last_name ?? '',
    phone: patient?.phone ?? '',
    email: patient?.email ?? '',
    date_of_birth: patient?.date_of_birth ?? '',
    gender: patient?.gender ?? '',
    address: patient?.address ?? '',
    city: patient?.city ?? '',
    allergies: patient?.allergies ?? '',
    notes: patient?.notes ?? '',
    emergency_contact_name: patient?.emergency_contact_name ?? '',
    emergency_contact_phone: patient?.emergency_contact_phone ?? '',
  });

  const set = (field: string) => (e: React.ChangeEvent<HTMLInputElement | HTMLTextAreaElement | HTMLSelectElement>) =>
    setForm(f => ({ ...f, [field]: e.target.value }));

  const handleSubmit = async (e: FormEvent) => {
    e.preventDefault();
    setLoading(true);
    try {
      const payload = Object.fromEntries(Object.entries(form).filter(([, v]) => v !== ''));
      if (isEdit) {
        await patientsApi.update(patient.id, payload);
        toast.success('Pacienti u përditësua');
      } else {
        await patientsApi.create(payload);
        toast.success('Pacienti u shtua me sukses');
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
      <div className="bg-white rounded-2xl shadow-xl w-full max-w-2xl max-h-[90vh] overflow-y-auto">
        <div className="flex items-center justify-between p-6 border-b border-gray-100 sticky top-0 bg-white">
          <h2 className="text-lg font-semibold text-gray-800">
            {isEdit ? 'Ndrysho Pacientin' : 'Pacienti i Ri'}
          </h2>
          <button onClick={onClose} className="text-gray-400 hover:text-gray-600">
            <X className="w-5 h-5" />
          </button>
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
          <div className="grid grid-cols-2 gap-4">
            <div>
              <label className="block text-sm font-medium text-gray-700 mb-1">Telefoni *</label>
              <input value={form.phone} onChange={set('phone')} required
                className="w-full px-3 py-2 border border-gray-300 rounded-lg text-sm focus:ring-2 focus:ring-primary-500 outline-none" />
            </div>
            <div>
              <label className="block text-sm font-medium text-gray-700 mb-1">Email</label>
              <input type="email" value={form.email} onChange={set('email')}
                className="w-full px-3 py-2 border border-gray-300 rounded-lg text-sm focus:ring-2 focus:ring-primary-500 outline-none" />
            </div>
          </div>
          <div className="grid grid-cols-2 gap-4">
            <div>
              <label className="block text-sm font-medium text-gray-700 mb-1">Data Lindjes</label>
              <input type="date" value={form.date_of_birth} onChange={set('date_of_birth')}
                className="w-full px-3 py-2 border border-gray-300 rounded-lg text-sm focus:ring-2 focus:ring-primary-500 outline-none" />
            </div>
            <div>
              <label className="block text-sm font-medium text-gray-700 mb-1">Gjinia</label>
              <select value={form.gender} onChange={set('gender')}
                className="w-full px-3 py-2 border border-gray-300 rounded-lg text-sm focus:ring-2 focus:ring-primary-500 outline-none">
                <option value="">— Zgjidh —</option>
                <option value="male">Mashkull</option>
                <option value="female">Femër</option>
                <option value="other">Tjetër</option>
              </select>
            </div>
          </div>
          <div className="grid grid-cols-2 gap-4">
            <div>
              <label className="block text-sm font-medium text-gray-700 mb-1">Adresa</label>
              <input value={form.address} onChange={set('address')}
                className="w-full px-3 py-2 border border-gray-300 rounded-lg text-sm focus:ring-2 focus:ring-primary-500 outline-none" />
            </div>
            <div>
              <label className="block text-sm font-medium text-gray-700 mb-1">Qyteti</label>
              <input value={form.city} onChange={set('city')}
                className="w-full px-3 py-2 border border-gray-300 rounded-lg text-sm focus:ring-2 focus:ring-primary-500 outline-none" />
            </div>
          </div>
          <div>
            <label className="block text-sm font-medium text-gray-700 mb-1">Alergji</label>
            <textarea value={form.allergies} onChange={set('allergies')} rows={2}
              className="w-full px-3 py-2 border border-gray-300 rounded-lg text-sm focus:ring-2 focus:ring-primary-500 outline-none resize-none"
              placeholder="P.sh.: Penicillinë, Latex..." />
          </div>
          <div>
            <label className="block text-sm font-medium text-gray-700 mb-1">Shënime</label>
            <textarea value={form.notes} onChange={set('notes')} rows={2}
              className="w-full px-3 py-2 border border-gray-300 rounded-lg text-sm focus:ring-2 focus:ring-primary-500 outline-none resize-none" />
          </div>
          <div className="grid grid-cols-2 gap-4">
            <div>
              <label className="block text-sm font-medium text-gray-700 mb-1">Kontakti Urgjent - Emri</label>
              <input value={form.emergency_contact_name} onChange={set('emergency_contact_name')}
                className="w-full px-3 py-2 border border-gray-300 rounded-lg text-sm focus:ring-2 focus:ring-primary-500 outline-none" />
            </div>
            <div>
              <label className="block text-sm font-medium text-gray-700 mb-1">Kontakti Urgjent - Tel</label>
              <input value={form.emergency_contact_phone} onChange={set('emergency_contact_phone')}
                className="w-full px-3 py-2 border border-gray-300 rounded-lg text-sm focus:ring-2 focus:ring-primary-500 outline-none" />
            </div>
          </div>

          <div className="flex gap-3 pt-2">
            <button type="button" onClick={onClose}
              className="flex-1 px-4 py-2.5 border border-gray-300 text-gray-700 rounded-lg text-sm font-medium hover:bg-gray-50 transition-colors">
              Anulo
            </button>
            <button type="submit" disabled={loading}
              className="flex-1 bg-primary-600 hover:bg-primary-700 disabled:bg-primary-400 text-white px-4 py-2.5 rounded-lg text-sm font-medium transition-colors">
              {loading ? 'Duke ruajtur...' : isEdit ? 'Ruaj Ndryshimet' : 'Shto Pacientin'}
            </button>
          </div>
        </form>
      </div>
    </div>
  );
}
