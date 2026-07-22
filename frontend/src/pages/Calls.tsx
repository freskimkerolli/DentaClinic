import { useState } from 'react';
import { useQuery } from '@tanstack/react-query';
import { Phone, PhoneIncoming, User as UserIcon, CalendarCheck, AlertTriangle } from 'lucide-react';
import { format } from 'date-fns';
import { callSessionsApi } from '../services/api';
import { CallSession } from '../types';

const STATUS_STYLES: Record<string, string> = {
  in_progress: 'bg-blue-100 text-blue-700',
  completed: 'bg-green-100 text-green-700',
  escalated: 'bg-amber-100 text-amber-700',
  failed: 'bg-red-100 text-red-700',
};

const STATUS_LABELS: Record<string, string> = {
  in_progress: 'Në vazhdim',
  completed: 'Përfunduar',
  escalated: 'Transferuar',
  failed: 'Dështoi',
};

export default function Calls() {
  const [selectedId, setSelectedId] = useState<number | null>(null);

  const { data: sessions = [] } = useQuery<CallSession[]>({
    queryKey: ['call-sessions'],
    queryFn: () => callSessionsApi.list().then(r => r.data),
    refetchInterval: 15000,
  });

  const { data: detail } = useQuery<CallSession>({
    queryKey: ['call-session', selectedId],
    queryFn: () => callSessionsApi.get(selectedId!).then(r => r.data),
    enabled: !!selectedId,
  });

  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-2xl font-bold text-gray-800">Thirrjet AI</h1>
        <p className="text-sm text-gray-500 mt-1">
          Bisedat telefonike që asistenti AI i ka zhvilluar me klientë
        </p>
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
        <div className="bg-white rounded-xl border border-gray-200">
          <div className="p-4 border-b border-gray-100 flex items-center gap-2">
            <PhoneIncoming className="w-4 h-4 text-purple-600" />
            <span className="text-sm font-medium text-gray-700">Thirrjet e fundit</span>
          </div>
          <div className="overflow-y-auto max-h-[32rem]">
            {sessions.length === 0 ? (
              <p className="text-sm text-gray-400 text-center py-10">Nuk ka thirrje ende</p>
            ) : sessions.map(s => (
              <button
                key={s.id}
                onClick={() => setSelectedId(s.id)}
                className={`w-full text-left px-4 py-3 border-b border-gray-50 hover:bg-gray-50 transition-colors ${selectedId === s.id ? 'bg-primary-50 border-l-2 border-l-primary-600' : ''}`}
              >
                <div className="flex items-center justify-between">
                  <p className="font-medium text-gray-800 text-sm">
                    {s.patient_name || s.phone_number}
                  </p>
                  <span className={`text-xs px-2 py-0.5 rounded-full ${STATUS_STYLES[s.status] || 'bg-gray-100 text-gray-600'}`}>
                    {STATUS_LABELS[s.status] || s.status}
                  </span>
                </div>
                <p className="text-xs text-gray-400 mt-0.5">
                  {s.phone_number} • {format(new Date(s.created_at), 'dd/MM/yyyy HH:mm')}
                </p>
              </button>
            ))}
          </div>
        </div>

        <div className="lg:col-span-2 space-y-4">
          {!selectedId || !detail ? (
            <div className="bg-white rounded-xl border border-gray-200 p-16 text-center">
              <Phone className="w-12 h-12 text-gray-200 mx-auto mb-3" />
              <p className="text-gray-500">Zgjidh një thirrje nga lista</p>
            </div>
          ) : (
            <>
              <div className="bg-white rounded-xl border border-gray-200 p-6">
                <div className="flex items-start justify-between">
                  <div>
                    <h2 className="text-lg font-semibold text-gray-800">
                      {detail.patient_name || 'Klient i panjohur'}
                    </h2>
                    <p className="text-sm text-gray-500">{detail.phone_number}</p>
                  </div>
                  <span className={`text-xs px-2.5 py-1 rounded-full ${STATUS_STYLES[detail.status] || 'bg-gray-100 text-gray-600'}`}>
                    {STATUS_LABELS[detail.status] || detail.status}
                  </span>
                </div>

                <div className="flex flex-wrap gap-4 mt-4 text-sm">
                  <div className="flex items-center gap-1.5 text-gray-500">
                    <UserIcon className="w-4 h-4" />
                    {detail.turns} radhë bisede
                  </div>
                  {detail.created_appointment_id && (
                    <div className="flex items-center gap-1.5 text-green-700">
                      <CalendarCheck className="w-4 h-4" />
                      Termin #{detail.created_appointment_id} u caktua
                    </div>
                  )}
                  {detail.status === 'escalated' && (
                    <div className="flex items-center gap-1.5 text-amber-700">
                      <AlertTriangle className="w-4 h-4" />
                      Transferuar tek stafi
                    </div>
                  )}
                </div>
              </div>

              <div className="bg-white rounded-xl border border-gray-200 p-6">
                <h3 className="text-sm font-semibold text-gray-700 mb-4">Transkripti</h3>
                <div className="space-y-3">
                  {(detail.transcript || []).map((turn, i) => (
                    <div
                      key={i}
                      className={`flex ${turn.role === 'user' ? 'justify-end' : 'justify-start'}`}
                    >
                      <div
                        className={`max-w-[80%] rounded-lg px-3 py-2 text-sm ${
                          turn.role === 'user'
                            ? 'bg-primary-600 text-white'
                            : 'bg-purple-50 text-gray-700 border border-purple-100'
                        }`}
                      >
                        {turn.content}
                      </div>
                    </div>
                  ))}
                </div>
              </div>
            </>
          )}
        </div>
      </div>
    </div>
  );
}
