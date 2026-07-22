import { useState } from 'react';
import { X, Phone, PhoneCall, PhoneOff, AlertTriangle, CheckCircle } from 'lucide-react';
import { useQuery } from '@tanstack/react-query';
import { format } from 'date-fns';
import toast from 'react-hot-toast';
import { callsApi } from '../services/api';
import { Appointment } from '../types';

interface Props {
  appointment: Appointment;
  onClose: () => void;
}

export default function CallModal({ appointment, onClose }: Props) {
  const [loading, setLoading] = useState(false);
  const [called, setCalled] = useState(false);
  const [phoneOverride, setPhoneOverride] = useState('');

  const { data: twilioStatus } = useQuery({
    queryKey: ['twilio-status'],
    queryFn: () => callsApi.status().then(r => r.data),
  });

  const patientPhone = appointment.patient?.phone ?? '';
  const patientName = appointment.patient
    ? `${appointment.patient.first_name} ${appointment.patient.last_name}`
    : 'Pacienti';
  const aptDate = format(new Date(appointment.appointment_datetime), 'dd/MM/yyyy HH:mm');

  const handleCall = async () => {
    const phone = phoneOverride.trim() || patientPhone;
    if (!phone) {
      toast.error('Nuk ka numër telefoni');
      return;
    }

    setLoading(true);
    try {
      await callsApi.callForAppointment(
        appointment.id,
        phoneOverride.trim() || undefined,
      );
      setCalled(true);
      toast.success(`Thirrja u nis tek ${phone}`);
    } catch (err: any) {
      const msg = err.response?.data?.detail || 'Gabim gjatë thirrjes';
      toast.error(msg);
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="fixed inset-0 z-50 flex items-center justify-center p-4 bg-black/50">
      <div className="bg-white rounded-2xl shadow-xl w-full max-w-md">
        <div className="flex items-center justify-between p-6 border-b border-gray-100">
          <div className="flex items-center gap-2">
            <Phone className="w-5 h-5 text-purple-600" />
            <h2 className="text-lg font-semibold text-gray-800">Thirr Pacientin</h2>
          </div>
          <button onClick={onClose}><X className="w-5 h-5 text-gray-400" /></button>
        </div>

        <div className="p-6 space-y-5">

          {/* Twilio status */}
          {twilioStatus && !twilioStatus.configured && (
            <div className="flex items-start gap-3 p-4 bg-amber-50 border border-amber-200 rounded-xl">
              <AlertTriangle className="w-5 h-5 text-amber-500 flex-shrink-0 mt-0.5" />
              <div>
                <p className="text-sm font-medium text-amber-800">Twilio nuk është konfiguruar</p>
                <p className="text-xs text-amber-600 mt-1">
                  Shto në <code className="bg-amber-100 px-1 rounded">.env</code>:<br />
                  <strong>TWILIO_ACCOUNT_SID</strong>, <strong>TWILIO_AUTH_TOKEN</strong>, <strong>TWILIO_PHONE_NUMBER</strong>
                </p>
                <a href="https://twilio.com" target="_blank" rel="noreferrer"
                  className="text-xs text-amber-700 underline mt-1 inline-block">
                  Regjistrohu falas te twilio.com →
                </a>
              </div>
            </div>
          )}

          {twilioStatus?.configured && (
            <div className="flex items-center gap-2 p-3 bg-green-50 border border-green-200 rounded-lg">
              <CheckCircle className="w-4 h-4 text-green-600" />
              <p className="text-sm text-green-700">
                Twilio aktiv • Numri: <strong>{twilioStatus.from_number}</strong>
              </p>
            </div>
          )}

          {/* Detajet e thirrjes */}
          <div className="bg-gray-50 rounded-xl p-4 space-y-2">
            <div className="flex justify-between text-sm">
              <span className="text-gray-500">Pacienti:</span>
              <span className="font-medium text-gray-800">{patientName}</span>
            </div>
            <div className="flex justify-between text-sm">
              <span className="text-gray-500">Numri:</span>
              <span className="font-medium text-gray-800">{patientPhone || '—'}</span>
            </div>
            <div className="flex justify-between text-sm">
              <span className="text-gray-500">Termini:</span>
              <span className="font-medium text-gray-800">{aptDate}</span>
            </div>
            <div className="flex justify-between text-sm">
              <span className="text-gray-500">Lloji:</span>
              <span className="font-medium text-gray-800">{appointment.appointment_type}</span>
            </div>
          </div>

          {/* Mesazhi që do thuhet */}
          <div className="p-4 bg-purple-50 border border-purple-100 rounded-xl">
            <p className="text-xs font-medium text-purple-600 mb-1">Mesazhi i thirrjes:</p>
            <p className="text-sm text-gray-700 italic">
              "Përshëndetje {patientName}. Ky është një kujtues automatik nga Klinika Dentare.
              Termini juaj është me datën {aptDate}, tek mjeku{' '}
              {appointment.doctor ? `Dr. ${appointment.doctor.last_name}` : 'tuaj'},
              për {appointment.appointment_type}. Ju lutem të jeni prezent 10 minuta para orarit."
            </p>
          </div>

          {/* Numër alternativ */}
          <div>
            <label className="block text-sm font-medium text-gray-700 mb-1">
              Numër tjetër (opsionale)
            </label>
            <input
              value={phoneOverride}
              onChange={e => setPhoneOverride(e.target.value)}
              placeholder={`${patientPhone} (parazgjedhur)`}
              className="w-full px-3 py-2 border border-gray-300 rounded-lg text-sm focus:ring-2 focus:ring-purple-500 outline-none"
            />
            <p className="text-xs text-gray-400 mt-1">Format: +38348625236</p>
          </div>

          {called && (
            <div className="flex items-center gap-2 p-3 bg-green-50 border border-green-200 rounded-lg">
              <PhoneCall className="w-4 h-4 text-green-600" />
              <p className="text-sm text-green-700 font-medium">
                Thirrja u nis me sukses! Pacienti do marrë telefonin brenda pak sekondave.
              </p>
            </div>
          )}

          <div className="flex gap-3 pt-1">
            <button
              type="button"
              onClick={onClose}
              className="flex-1 px-4 py-2.5 border border-gray-300 text-gray-700 rounded-lg text-sm font-medium hover:bg-gray-50"
            >
              <PhoneOff className="w-4 h-4 inline mr-1.5" />
              Mbyll
            </button>
            <button
              onClick={handleCall}
              disabled={loading || !twilioStatus?.configured}
              className="flex-1 bg-purple-600 hover:bg-purple-700 disabled:bg-gray-300 disabled:cursor-not-allowed text-white px-4 py-2.5 rounded-lg text-sm font-medium transition-colors"
            >
              {loading ? (
                'Duke thirrur...'
              ) : (
                <><Phone className="w-4 h-4 inline mr-1.5" />Thirr Tani</>
              )}
            </button>
          </div>
        </div>
      </div>
    </div>
  );
}
