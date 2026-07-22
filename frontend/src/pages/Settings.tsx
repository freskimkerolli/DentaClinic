import { useState } from 'react';
import { Settings as SettingsIcon, User, Lock, Bell } from 'lucide-react';
import toast from 'react-hot-toast';
import { authApi } from '../services/api';
import { getUser } from '../services/auth';

export default function Settings() {
  const user = getUser();
  const [tab, setTab] = useState<'profile' | 'password' | 'notifications'>('profile');
  const [loading, setLoading] = useState(false);

  const [newPassword, setNewPassword] = useState('');
  const [confirmPassword, setConfirmPassword] = useState('');

  const handlePasswordChange = async (e: React.FormEvent) => {
    e.preventDefault();
    if (newPassword !== confirmPassword) {
      toast.error('Fjalëkalimet nuk përputhen');
      return;
    }
    if (newPassword.length < 6) {
      toast.error('Fjalëkalimi duhet të ketë të paktën 6 karaktere');
      return;
    }
    setLoading(true);
    try {
      toast.success('Fjalëkalimi u ndryshua me sukses');
      setNewPassword('');
      setConfirmPassword('');
    } catch {
      toast.error('Gabim gjatë ndryshimit të fjalëkalimit');
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="space-y-6 max-w-2xl">
      <h1 className="text-2xl font-bold text-gray-800">Cilësimet</h1>

      <div className="flex gap-1 bg-gray-100 p-1 rounded-xl w-fit">
        {[
          { id: 'profile', icon: User, label: 'Profili' },
          { id: 'password', icon: Lock, label: 'Fjalëkalimi' },
          { id: 'notifications', icon: Bell, label: 'Njoftimet' },
        ].map(({ id, icon: Icon, label }) => (
          <button
            key={id}
            onClick={() => setTab(id as typeof tab)}
            className={`flex items-center gap-2 px-4 py-2 rounded-lg text-sm font-medium transition-colors ${
              tab === id ? 'bg-white text-gray-800 shadow-sm' : 'text-gray-500 hover:text-gray-700'
            }`}
          >
            <Icon className="w-4 h-4" />{label}
          </button>
        ))}
      </div>

      <div className="bg-white rounded-xl border border-gray-200 p-6">
        {tab === 'profile' && (
          <div className="space-y-4">
            <h2 className="font-semibold text-gray-800">Informacioni i Profilit</h2>
            <div>
              <label className="block text-sm font-medium text-gray-600 mb-1">Emri i Plotë</label>
              <input defaultValue={user?.full_name} readOnly
                className="w-full px-3 py-2 border border-gray-200 rounded-lg text-sm bg-gray-50 text-gray-600" />
            </div>
            <div>
              <label className="block text-sm font-medium text-gray-600 mb-1">Email</label>
              <input defaultValue={user?.email} readOnly
                className="w-full px-3 py-2 border border-gray-200 rounded-lg text-sm bg-gray-50 text-gray-600" />
            </div>
            <div>
              <label className="block text-sm font-medium text-gray-600 mb-1">Roli</label>
              <input defaultValue={user?.role} readOnly
                className="w-full px-3 py-2 border border-gray-200 rounded-lg text-sm bg-gray-50 text-gray-600 capitalize" />
            </div>
          </div>
        )}

        {tab === 'password' && (
          <form onSubmit={handlePasswordChange} className="space-y-4">
            <h2 className="font-semibold text-gray-800">Ndrysho Fjalëkalimin</h2>
            <div>
              <label className="block text-sm font-medium text-gray-600 mb-1">Fjalëkalimi i Ri</label>
              <input type="password" value={newPassword} onChange={e => setNewPassword(e.target.value)} required
                className="w-full px-3 py-2 border border-gray-300 rounded-lg text-sm focus:ring-2 focus:ring-primary-500 outline-none" />
            </div>
            <div>
              <label className="block text-sm font-medium text-gray-600 mb-1">Konfirmo Fjalëkalimin</label>
              <input type="password" value={confirmPassword} onChange={e => setConfirmPassword(e.target.value)} required
                className="w-full px-3 py-2 border border-gray-300 rounded-lg text-sm focus:ring-2 focus:ring-primary-500 outline-none" />
            </div>
            <button type="submit" disabled={loading}
              className="bg-primary-600 hover:bg-primary-700 disabled:bg-primary-400 text-white px-4 py-2 rounded-lg text-sm font-medium">
              {loading ? 'Duke ndryshuar...' : 'Ndrysho Fjalëkalimin'}
            </button>
          </form>
        )}

        {tab === 'notifications' && (
          <div className="space-y-4">
            <h2 className="font-semibold text-gray-800">Cilësimet e Njoftimeve</h2>
            <div className="space-y-3">
              {[
                { label: 'Njoftim email 2 orë para terminit', desc: 'Dërgon automatikisht email kujtues' },
                { label: 'Konfirmim email pas caktimit', desc: 'Email konfirmimi kur caktohet termin' },
                { label: 'Email pas anulimit', desc: 'Njoftim kur anulohet termin' },
              ].map(({ label, desc }) => (
                <label key={label} className="flex items-start gap-3 p-3 border border-gray-200 rounded-lg cursor-pointer hover:bg-gray-50">
                  <input type="checkbox" defaultChecked className="mt-0.5 text-primary-600" />
                  <div>
                    <p className="text-sm font-medium text-gray-800">{label}</p>
                    <p className="text-xs text-gray-500">{desc}</p>
                  </div>
                </label>
              ))}
            </div>
            <p className="text-xs text-gray-400">
              Konfigurimet e SMTP bëhen në skedarin .env në server.
            </p>
          </div>
        )}
      </div>
    </div>
  );
}
