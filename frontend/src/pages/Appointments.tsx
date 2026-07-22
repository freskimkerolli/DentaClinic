import { useState } from 'react';
import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query';
import { Plus, Calendar, Edit, XCircle, CheckCircle, Phone } from 'lucide-react';
import { format } from 'date-fns';
import toast from 'react-hot-toast';
import { appointmentsApi, callsApi } from '../services/api';
import { Appointment, AppointmentStatus } from '../types';
import StatusBadge from '../components/StatusBadge';
import AppointmentModal from '../components/AppointmentModal';
import CallModal from '../components/CallModal';

const STATUS_OPTIONS: { value: AppointmentStatus | ''; label: string }[] = [
  { value: '', label: 'Të gjitha' },
  { value: 'scheduled', label: 'Planifikuara' },
  { value: 'confirmed', label: 'Konfirmuara' },
  { value: 'completed', label: 'Kryera' },
  { value: 'cancelled', label: 'Anuluara' },
];

export default function Appointments() {
  const [filterStatus, setFilterStatus] = useState<AppointmentStatus | ''>('');
  const [startDate, setStartDate] = useState(format(new Date(), 'yyyy-MM-dd'));
  const [endDate, setEndDate] = useState('');
  const [showModal, setShowModal] = useState(false);
  const [showCallModal, setShowCallModal] = useState(false);
  const [selected, setSelected] = useState<Appointment | null>(null);
  const qc = useQueryClient();

  const params: Record<string, string> = { start_date: startDate };
  if (endDate) params.end_date = endDate;
  if (filterStatus) params.status = filterStatus;

  const { data: appointments = [], isLoading } = useQuery<Appointment[]>({
    queryKey: ['appointments', params],
    queryFn: () => appointmentsApi.list(params).then(r => r.data),
  });

  const cancelMutation = useMutation({
    mutationFn: (id: number) => appointmentsApi.cancel(id),
    onSuccess: () => {
      toast.success('Termini u anulua');
      qc.invalidateQueries({ queryKey: ['appointments'] });
      qc.invalidateQueries({ queryKey: ['today-appointments'] });
      qc.invalidateQueries({ queryKey: ['stats'] });
    },
  });

  const completeMutation = useMutation({
    mutationFn: (id: number) => appointmentsApi.update(id, { status: 'completed' }),
    onSuccess: () => {
      toast.success('Termini u shënua si i kryer');
      qc.invalidateQueries({ queryKey: ['appointments'] });
    },
  });

  return (
    <div className="space-y-6">
      <div className="flex items-center justify-between">
        <h1 className="text-2xl font-bold text-gray-800">Terminet</h1>
        <button
          onClick={() => { setSelected(null); setShowModal(true); }}
          className="flex items-center gap-2 bg-primary-600 hover:bg-primary-700 text-white px-4 py-2 rounded-lg text-sm font-medium"
        >
          <Plus className="w-4 h-4" /> Termin i Ri
        </button>
      </div>

      <div className="bg-white rounded-xl border border-gray-200 p-4">
        <div className="flex flex-wrap gap-4 items-end">
          <div>
            <label className="block text-xs font-medium text-gray-500 mb-1">Nga data</label>
            <input type="date" value={startDate} onChange={e => setStartDate(e.target.value)}
              className="px-3 py-2 border border-gray-200 rounded-lg text-sm focus:ring-2 focus:ring-primary-500 outline-none" />
          </div>
          <div>
            <label className="block text-xs font-medium text-gray-500 mb-1">Deri data</label>
            <input type="date" value={endDate} onChange={e => setEndDate(e.target.value)}
              className="px-3 py-2 border border-gray-200 rounded-lg text-sm focus:ring-2 focus:ring-primary-500 outline-none" />
          </div>
          <div>
            <label className="block text-xs font-medium text-gray-500 mb-1">Statusi</label>
            <select value={filterStatus} onChange={e => setFilterStatus(e.target.value as AppointmentStatus | '')}
              className="px-3 py-2 border border-gray-200 rounded-lg text-sm focus:ring-2 focus:ring-primary-500 outline-none">
              {STATUS_OPTIONS.map(o => <option key={o.value} value={o.value}>{o.label}</option>)}
            </select>
          </div>
        </div>
      </div>

      <div className="bg-white rounded-xl border border-gray-200">
        {isLoading ? (
          <div className="p-8 text-center text-gray-400">Duke ngarkuar...</div>
        ) : appointments.length === 0 ? (
          <div className="p-12 text-center">
            <Calendar className="w-12 h-12 text-gray-200 mx-auto mb-3" />
            <p className="text-gray-500">Nuk ka termine</p>
          </div>
        ) : (
          <div className="overflow-x-auto">
            <table className="w-full">
              <thead>
                <tr className="border-b border-gray-100 bg-gray-50">
                  <th className="text-left px-6 py-3 text-xs font-medium text-gray-500 uppercase">Data & Ora</th>
                  <th className="text-left px-6 py-3 text-xs font-medium text-gray-500 uppercase">Pacienti</th>
                  <th className="text-left px-6 py-3 text-xs font-medium text-gray-500 uppercase hidden md:table-cell">Mjeku</th>
                  <th className="text-left px-6 py-3 text-xs font-medium text-gray-500 uppercase hidden sm:table-cell">Lloji</th>
                  <th className="text-left px-6 py-3 text-xs font-medium text-gray-500 uppercase">Statusi</th>
                  <th className="px-6 py-3"></th>
                </tr>
              </thead>
              <tbody className="divide-y divide-gray-50">
                {appointments.map((apt) => (
                  <tr key={apt.id} className="hover:bg-gray-50 transition-colors">
                    <td className="px-6 py-4">
                      <p className="font-medium text-gray-800">{format(new Date(apt.appointment_datetime), 'dd/MM/yyyy')}</p>
                      <p className="text-sm text-primary-600 font-semibold">{format(new Date(apt.appointment_datetime), 'HH:mm')}</p>
                    </td>
                    <td className="px-6 py-4">
                      <p className="font-medium text-gray-800">
                        {apt.patient?.first_name} {apt.patient?.last_name}
                      </p>
                      <p className="text-xs text-gray-400">{apt.patient?.phone}</p>
                    </td>
                    <td className="px-6 py-4 hidden md:table-cell text-sm text-gray-600">
                      Dr. {apt.doctor?.last_name}
                    </td>
                    <td className="px-6 py-4 hidden sm:table-cell text-sm text-gray-600">
                      {apt.appointment_type}
                    </td>
                    <td className="px-6 py-4">
                      <StatusBadge status={apt.status} />
                    </td>
                    <td className="px-6 py-4">
                      <div className="flex items-center gap-1 justify-end">
                        {apt.status !== 'cancelled' && apt.status !== 'completed' && (
                          <>
                            <button
                              onClick={() => completeMutation.mutate(apt.id)}
                              className="p-1.5 text-gray-400 hover:text-green-600 hover:bg-green-50 rounded-lg"
                              title="Shëno si i kryer"
                            >
                              <CheckCircle className="w-4 h-4" />
                            </button>
                            <button
                              onClick={() => { setSelected(apt); setShowModal(true); }}
                              className="p-1.5 text-gray-400 hover:text-primary-600 hover:bg-primary-50 rounded-lg"
                              title="Ndrysho"
                            >
                              <Edit className="w-4 h-4" />
                            </button>
                            <button
                              onClick={() => { setSelected(apt); setShowCallModal(true); }}
                              className="p-1.5 text-gray-400 hover:text-purple-600 hover:bg-purple-50 rounded-lg"
                              title="Thirr pacientin"
                            >
                              <Phone className="w-4 h-4" />
                            </button>
                            <button
                              onClick={() => { if (confirm('Anulo terminin?')) cancelMutation.mutate(apt.id); }}
                              className="p-1.5 text-gray-400 hover:text-red-600 hover:bg-red-50 rounded-lg"
                              title="Anulo"
                            >
                              <XCircle className="w-4 h-4" />
                            </button>
                          </>
                        )}
                      </div>
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        )}
      </div>

      {showModal && (
        <AppointmentModal
          appointment={selected}
          onClose={() => setShowModal(false)}
          onSuccess={() => {
            setShowModal(false);
            qc.invalidateQueries({ queryKey: ['appointments'] });
            qc.invalidateQueries({ queryKey: ['today-appointments'] });
            qc.invalidateQueries({ queryKey: ['stats'] });
          }}
        />
      )}

      {showCallModal && selected && (
        <CallModal
          appointment={selected}
          onClose={() => { setShowCallModal(false); setSelected(null); }}
        />
      )}
    </div>
  );
}
