import clsx from 'clsx';
import { AppointmentStatus } from '../types';

const statusConfig: Record<AppointmentStatus, { label: string; className: string }> = {
  scheduled: { label: 'Planifikuar', className: 'bg-blue-100 text-blue-700' },
  confirmed: { label: 'Konfirmuar', className: 'bg-green-100 text-green-700' },
  completed: { label: 'Kryer', className: 'bg-gray-100 text-gray-600' },
  cancelled: { label: 'Anuluar', className: 'bg-red-100 text-red-700' },
  no_show: { label: 'Mungoi', className: 'bg-orange-100 text-orange-700' },
};

export default function StatusBadge({ status }: { status: AppointmentStatus }) {
  const config = statusConfig[status] ?? { label: status, className: 'bg-gray-100 text-gray-600' };
  return (
    <span className={clsx('px-2.5 py-0.5 rounded-full text-xs font-medium', config.className)}>
      {config.label}
    </span>
  );
}
