import { useState } from 'react';
import { useQuery, useQueryClient } from '@tanstack/react-query';
import { Plus, UserCheck, Phone, Mail, Clock } from 'lucide-react';
import toast from 'react-hot-toast';
import { doctorsApi } from '../services/api';
import { Doctor } from '../types';
import DoctorModal from '../components/DoctorModal';

export default function Doctors() {
  const [showModal, setShowModal] = useState(false);
  const [selected, setSelected] = useState<Doctor | null>(null);
  const qc = useQueryClient();

  const { data: doctors = [], isLoading } = useQuery<Doctor[]>({
    queryKey: ['doctors'],
    queryFn: () => doctorsApi.list().then(r => r.data),
  });

  return (
    <div className="space-y-6">
      <div className="flex items-center justify-between">
        <h1 className="text-2xl font-bold text-gray-800">Mjekët</h1>
        <button
          onClick={() => { setSelected(null); setShowModal(true); }}
          className="flex items-center gap-2 bg-primary-600 hover:bg-primary-700 text-white px-4 py-2 rounded-lg text-sm font-medium"
        >
          <Plus className="w-4 h-4" /> Mjek i Ri
        </button>
      </div>

      {isLoading ? (
        <div className="text-center py-12 text-gray-400">Duke ngarkuar...</div>
      ) : (
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
          {doctors.map((d) => (
            <div key={d.id} className="bg-white rounded-xl border border-gray-200 p-6 hover:shadow-md transition-shadow">
              <div className="flex items-start gap-4">
                <div className="w-14 h-14 rounded-xl bg-primary-100 flex items-center justify-center text-primary-700 font-bold text-lg flex-shrink-0">
                  {d.first_name[0]}{d.last_name[0]}
                </div>
                <div className="flex-1 min-w-0">
                  <h3 className="font-semibold text-gray-800">{d.full_name}</h3>
                  <p className="text-sm text-primary-600">{d.specialization}</p>
                </div>
              </div>
              <div className="mt-4 space-y-2">
                {d.phone && (
                  <div className="flex items-center gap-2 text-sm text-gray-600">
                    <Phone className="w-4 h-4 text-gray-400" />{d.phone}
                  </div>
                )}
                <div className="flex items-center gap-2 text-sm text-gray-600">
                  <Mail className="w-4 h-4 text-gray-400" />{d.email}
                </div>
                <div className="flex items-center gap-2 text-sm text-gray-600">
                  <Clock className="w-4 h-4 text-gray-400" />{d.appointment_duration_minutes} min/termin
                </div>
                {d.available_days && d.available_days.length > 0 && (
                  <div className="flex items-center gap-2 text-sm text-gray-600">
                    <UserCheck className="w-4 h-4 text-gray-400" />
                    <span className="text-xs">{d.available_days.join(', ')}</span>
                  </div>
                )}
              </div>
              <button
                onClick={() => { setSelected(d); setShowModal(true); }}
                className="mt-4 w-full py-2 border border-gray-200 text-gray-600 rounded-lg text-sm hover:bg-gray-50 transition-colors"
              >
                Ndrysho
              </button>
            </div>
          ))}
        </div>
      )}

      {showModal && (
        <DoctorModal
          doctor={selected}
          onClose={() => setShowModal(false)}
          onSuccess={() => { setShowModal(false); qc.invalidateQueries({ queryKey: ['doctors'] }); }}
        />
      )}
    </div>
  );
}
