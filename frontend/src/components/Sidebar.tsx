import { NavLink } from 'react-router-dom';
import {
  LayoutDashboard, Users, Calendar, FileText, UserCheck,
  MessageSquare, Settings, X, Stethoscope, Phone
} from 'lucide-react';
import clsx from 'clsx';

const nav = [
  { to: '/dashboard', icon: LayoutDashboard, label: 'Ballina' },
  { to: '/patients', icon: Users, label: 'Pacientët' },
  { to: '/appointments', icon: Calendar, label: 'Terminet' },
  { to: '/doctors', icon: UserCheck, label: 'Mjekët' },
  { to: '/history', icon: FileText, label: 'Historia' },
  { to: '/ai', icon: MessageSquare, label: 'AI Asistenti' },
  { to: '/calls', icon: Phone, label: 'Thirrjet AI' },
];

interface Props {
  open: boolean;
  onClose: () => void;
}

export default function Sidebar({ open, onClose }: Props) {
  return (
    <>
      {open && (
        <div className="fixed inset-0 z-20 bg-black/50 lg:hidden" onClick={onClose} />
      )}
      <aside className={clsx(
        'fixed inset-y-0 left-0 z-30 w-64 bg-white border-r border-gray-200 transform transition-transform duration-200 ease-in-out lg:relative lg:translate-x-0',
        open ? 'translate-x-0' : '-translate-x-full'
      )}>
        <div className="flex items-center justify-between h-16 px-6 border-b border-gray-200 bg-primary-700">
          <div className="flex items-center gap-2">
            <Stethoscope className="w-6 h-6 text-white" />
            <span className="font-bold text-white text-lg">DentaClinic</span>
          </div>
          <button onClick={onClose} className="lg:hidden text-white">
            <X className="w-5 h-5" />
          </button>
        </div>

        <nav className="p-4 space-y-1">
          {nav.map(({ to, icon: Icon, label }) => (
            <NavLink
              key={to}
              to={to}
              onClick={onClose}
              className={({ isActive }) =>
                clsx(
                  'flex items-center gap-3 px-3 py-2.5 rounded-lg text-sm font-medium transition-colors',
                  isActive
                    ? 'bg-primary-50 text-primary-700 border border-primary-100'
                    : 'text-gray-600 hover:bg-gray-100 hover:text-gray-900'
                )
              }
            >
              <Icon className="w-5 h-5 flex-shrink-0" />
              {label}
            </NavLink>
          ))}
        </nav>

        <div className="absolute bottom-0 left-0 right-0 p-4 border-t border-gray-200">
          <NavLink
            to="/settings"
            className="flex items-center gap-3 px-3 py-2.5 rounded-lg text-sm font-medium text-gray-600 hover:bg-gray-100"
          >
            <Settings className="w-5 h-5" />
            Cilësimet
          </NavLink>
        </div>
      </aside>
    </>
  );
}
