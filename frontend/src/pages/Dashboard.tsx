import { useQuery } from '@tanstack/react-query';
import { Calendar, Users, Clock, CheckCircle, AlertCircle } from 'lucide-react';
import { format } from 'date-fns';
import { sq } from 'date-fns/locale';
import StatCard from '../components/StatCard';
import StatusBadge from '../components/StatusBadge';
import { appointmentsApi } from '../services/api';
import { Appointment } from '../types';

export default function Dashboard() {
  const { data: stats } = useQuery({
    queryKey: ['stats'],
    queryFn: () => appointmentsApi.stats().then(r => r.data),
    refetchInterval: 30000,
  });

  const { data: todayAppointments = [] } = useQuery<Appointment[]>({
    queryKey: ['today-appointments'],
    queryFn: () => appointmentsApi.today().then(r => r.data),
    refetchInterval: 30000,
  });

  const now = new Date();

  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-2xl font-bold text-gray-800">Ballina</h1>
        <p className="text-gray-500 text-sm mt-1">
          {format(now, "EEEE, d MMMM yyyy", { locale: sq })} • {format(now, "HH:mm")}
        </p>
      </div>

      <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-4">
        <StatCard
          title="Pacientë Gjithsej"
          value={stats?.total_patients ?? '—'}
          icon={Users}
          color="blue"
          subtitle="Pacientë aktivë"
        />
        <StatCard
          title="Termine Sot"
          value={stats?.today_appointments ?? '—'}
          icon={Calendar}
          color="green"
          subtitle="Në ditën e sotme"
        />
        <StatCard
          title="Kjo Javë"
          value={stats?.week_appointments ?? '—'}
          icon={Clock}
          color="purple"
          subtitle="Termine javore"
        />
        <StatCard
          title="Në Pritje"
          value={stats?.pending_appointments ?? '—'}
          icon={AlertCircle}
          color="yellow"
          subtitle="Termine të ardhshme"
        />
      </div>

      <div className="bg-white rounded-xl border border-gray-200">
        <div className="flex items-center justify-between p-6 border-b border-gray-100">
          <div className="flex items-center gap-2">
            <Calendar className="w-5 h-5 text-primary-600" />
            <h2 className="font-semibold text-gray-800">Terminet e Sotme</h2>
          </div>
          <span className="text-sm text-gray-500">{format(now, 'd MMMM yyyy', { locale: sq })}</span>
        </div>

        {todayAppointments.length === 0 ? (
          <div className="p-12 text-center">
            <CheckCircle className="w-12 h-12 text-green-300 mx-auto mb-3" />
            <p className="text-gray-500">Nuk ka termine sot</p>
          </div>
        ) : (
          <div className="divide-y divide-gray-50">
            {todayAppointments.map((apt) => {
              const time = format(new Date(apt.appointment_datetime), 'HH:mm');
              const isPast = new Date(apt.appointment_datetime) < now;
              return (
                <div key={apt.id} className={`flex items-center gap-4 px-6 py-4 hover:bg-gray-50 transition-colors ${isPast ? 'opacity-60' : ''}`}>
                  <div className="w-14 text-center">
                    <span className="text-lg font-bold text-primary-600">{time}</span>
                  </div>
                  <div className="flex-1 min-w-0">
                    <p className="font-medium text-gray-800 truncate">
                      {apt.patient?.first_name} {apt.patient?.last_name}
                    </p>
                    <p className="text-sm text-gray-500 truncate">
                      {apt.appointment_type} • Dr. {apt.doctor?.last_name}
                    </p>
                  </div>
                  <div className="flex items-center gap-3">
                    <StatusBadge status={apt.status} />
                    <span className="text-xs text-gray-400 hidden sm:block">{apt.duration_minutes} min</span>
                  </div>
                </div>
              );
            })}
          </div>
        )}
      </div>
    </div>
  );
}
