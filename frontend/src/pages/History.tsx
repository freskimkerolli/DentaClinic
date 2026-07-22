import { useState } from 'react';
import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query';
import { FileText, Plus, Trash2, Search, Bot } from 'lucide-react';
import { format } from 'date-fns';
import toast from 'react-hot-toast';
import { patientsApi, medicalRecordsApi, aiApi } from '../services/api';
import { Patient, MedicalRecord } from '../types';

export default function History() {
  const [search, setSearch] = useState('');
  const [selectedPatient, setSelectedPatient] = useState<Patient | null>(null);
  const [showForm, setShowForm] = useState(false);
  const [aiSummary, setAiSummary] = useState('');
  const [loadingSummary, setLoadingSummary] = useState(false);
  const qc = useQueryClient();

  const { data: patients = [] } = useQuery<Patient[]>({
    queryKey: ['patients', search],
    queryFn: () => patientsApi.list(search || undefined).then(r => r.data),
  });

  const { data: records = [] } = useQuery<MedicalRecord[]>({
    queryKey: ['records', selectedPatient?.id],
    queryFn: () => selectedPatient ? medicalRecordsApi.listByPatient(selectedPatient.id).then(r => r.data) : Promise.resolve([]),
    enabled: !!selectedPatient,
  });

  const deleteMutation = useMutation({
    mutationFn: (id: number) => medicalRecordsApi.delete(id),
    onSuccess: () => {
      toast.success('Rekord u fshi');
      qc.invalidateQueries({ queryKey: ['records'] });
    },
  });

  const handleAISummary = async () => {
    if (!selectedPatient) return;
    setLoadingSummary(true);
    setAiSummary('');
    try {
      const res = await aiApi.patientSummary(selectedPatient.id);
      setAiSummary(res.data.summary);
    } catch {
      toast.error('Gabim gjatë gjenerimit të përmbledhjes');
    } finally {
      setLoadingSummary(false);
    }
  };

  return (
    <div className="space-y-6">
      <h1 className="text-2xl font-bold text-gray-800">Historia Mjekësore</h1>

      <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
        <div className="bg-white rounded-xl border border-gray-200">
          <div className="p-4 border-b border-gray-100">
            <div className="relative">
              <Search className="absolute left-3 top-1/2 -translate-y-1/2 w-4 h-4 text-gray-400" />
              <input
                value={search}
                onChange={e => setSearch(e.target.value)}
                placeholder="Kërko pacientin..."
                className="w-full pl-9 pr-4 py-2 border border-gray-200 rounded-lg text-sm focus:ring-2 focus:ring-primary-500 outline-none"
              />
            </div>
          </div>
          <div className="overflow-y-auto max-h-96">
            {patients.map(p => (
              <button
                key={p.id}
                onClick={() => { setSelectedPatient(p); setAiSummary(''); }}
                className={`w-full text-left px-4 py-3 border-b border-gray-50 hover:bg-gray-50 transition-colors ${selectedPatient?.id === p.id ? 'bg-primary-50 border-l-2 border-l-primary-600' : ''}`}
              >
                <p className="font-medium text-gray-800 text-sm">{p.full_name}</p>
                <p className="text-xs text-gray-400">{p.phone}</p>
              </button>
            ))}
          </div>
        </div>

        <div className="lg:col-span-2 space-y-4">
          {selectedPatient ? (
            <>
              <div className="bg-white rounded-xl border border-gray-200 p-6">
                <div className="flex items-start justify-between">
                  <div>
                    <h2 className="text-lg font-semibold text-gray-800">{selectedPatient.full_name}</h2>
                    <p className="text-sm text-gray-500">{selectedPatient.phone} • {selectedPatient.email || '—'}</p>
                    {selectedPatient.allergies && (
                      <p className="text-sm text-red-600 mt-1">⚠️ Alergji: {selectedPatient.allergies}</p>
                    )}
                  </div>
                  <div className="flex gap-2">
                    <button
                      onClick={handleAISummary}
                      disabled={loadingSummary}
                      className="flex items-center gap-1.5 px-3 py-1.5 bg-purple-50 text-purple-700 border border-purple-200 rounded-lg text-sm hover:bg-purple-100 disabled:opacity-50"
                    >
                      <Bot className="w-4 h-4" />
                      {loadingSummary ? 'Duke gjeneruar...' : 'AI Përmbledhje'}
                    </button>
                    <button
                      onClick={() => setShowForm(true)}
                      className="flex items-center gap-1.5 px-3 py-1.5 bg-primary-600 text-white rounded-lg text-sm hover:bg-primary-700"
                    >
                      <Plus className="w-4 h-4" /> Rekord i Ri
                    </button>
                  </div>
                </div>

                {aiSummary && (
                  <div className="mt-4 p-4 bg-purple-50 border border-purple-200 rounded-lg">
                    <div className="flex items-center gap-2 mb-2">
                      <Bot className="w-4 h-4 text-purple-600" />
                      <span className="text-sm font-medium text-purple-700">Përmbledhje AI</span>
                    </div>
                    <p className="text-sm text-gray-700">{aiSummary}</p>
                  </div>
                )}
              </div>

              {showForm && <RecordForm patientId={selectedPatient.id} onClose={() => setShowForm(false)} onSuccess={() => { setShowForm(false); qc.invalidateQueries({ queryKey: ['records'] }); }} />}

              <div className="space-y-3">
                {records.length === 0 ? (
                  <div className="bg-white rounded-xl border border-gray-200 p-12 text-center">
                    <FileText className="w-10 h-10 text-gray-200 mx-auto mb-3" />
                    <p className="text-gray-500">Nuk ka rekorde mjekësore</p>
                  </div>
                ) : records.map(r => (
                  <div key={r.id} className="bg-white rounded-xl border border-gray-200 p-5">
                    <div className="flex items-start justify-between">
                      <div className="flex-1">
                        <div className="flex items-center gap-2 mb-1">
                          <span className="text-xs px-2 py-0.5 bg-blue-100 text-blue-700 rounded-full">{r.record_type}</span>
                          <span className="text-xs text-gray-400">{format(new Date(r.record_date), 'dd/MM/yyyy')}</span>
                          {r.cost && (
                            <span className={`text-xs px-2 py-0.5 rounded-full ${r.is_paid ? 'bg-green-100 text-green-700' : 'bg-red-100 text-red-700'}`}>
                              {r.cost}€ {r.is_paid ? '✓ Paguar' : '⚠ Pa Paguar'}
                            </span>
                          )}
                        </div>
                        <h3 className="font-medium text-gray-800">{r.title}</h3>
                        {r.diagnosis && <p className="text-sm text-gray-600 mt-1"><strong>Diagnoza:</strong> {r.diagnosis}</p>}
                        {r.treatment && <p className="text-sm text-gray-600"><strong>Trajtimi:</strong> {r.treatment}</p>}
                        {r.prescription && <p className="text-sm text-gray-600"><strong>Receta:</strong> {r.prescription}</p>}
                        {r.description && <p className="text-sm text-gray-500 mt-1">{r.description}</p>}
                      </div>
                      <button onClick={() => { if (confirm('Fshi rekordin?')) deleteMutation.mutate(r.id); }}
                        className="p-1.5 text-gray-400 hover:text-red-600 hover:bg-red-50 rounded-lg ml-3">
                        <Trash2 className="w-4 h-4" />
                      </button>
                    </div>
                  </div>
                ))}
              </div>
            </>
          ) : (
            <div className="bg-white rounded-xl border border-gray-200 p-16 text-center">
              <FileText className="w-12 h-12 text-gray-200 mx-auto mb-3" />
              <p className="text-gray-500">Zgjidh një pacient nga lista</p>
            </div>
          )}
        </div>
      </div>
    </div>
  );
}

function RecordForm({ patientId, onClose, onSuccess }: { patientId: number; onClose: () => void; onSuccess: () => void }) {
  const [loading, setLoading] = useState(false);
  const [form, setForm] = useState({
    title: '', record_type: 'Shënim', diagnosis: '', treatment: '', prescription: '',
    description: '', cost: '', is_paid: '0',
  });
  const set = (f: string) => (e: React.ChangeEvent<HTMLInputElement | HTMLTextAreaElement | HTMLSelectElement>) =>
    setForm(prev => ({ ...prev, [f]: e.target.value }));

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    setLoading(true);
    try {
      const payload: Record<string, unknown> = { patient_id: patientId, ...form, is_paid: Number(form.is_paid) };
      if (form.cost) payload.cost = Number(form.cost);
      else delete payload.cost;
      ['diagnosis', 'treatment', 'prescription', 'description'].forEach(k => { if (!form[k as keyof typeof form]) delete payload[k]; });
      await medicalRecordsApi.create(payload);
      toast.success('Rekord u shtua me sukses');
      onSuccess();
    } catch {
      toast.error('Gabim gjatë ruajtjes');
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="bg-white rounded-xl border border-primary-200 p-6">
      <h3 className="font-semibold text-gray-800 mb-4">Rekord i Ri Mjekësor</h3>
      <form onSubmit={handleSubmit} className="space-y-3">
        <div className="grid grid-cols-2 gap-3">
          <div>
            <label className="block text-xs font-medium text-gray-600 mb-1">Titulli *</label>
            <input value={form.title} onChange={set('title')} required className="w-full px-3 py-2 border border-gray-300 rounded-lg text-sm focus:ring-2 focus:ring-primary-500 outline-none" />
          </div>
          <div>
            <label className="block text-xs font-medium text-gray-600 mb-1">Lloji</label>
            <select value={form.record_type} onChange={set('record_type')} className="w-full px-3 py-2 border border-gray-300 rounded-lg text-sm focus:ring-2 focus:ring-primary-500 outline-none">
              {['Diagnozë','Trajtim','Recetë','Radiografi','Rezultat Laboratori','Kirurgji','Shënim'].map(t => <option key={t}>{t}</option>)}
            </select>
          </div>
        </div>
        <input value={form.diagnosis} onChange={set('diagnosis')} placeholder="Diagnoza" className="w-full px-3 py-2 border border-gray-300 rounded-lg text-sm focus:ring-2 focus:ring-primary-500 outline-none" />
        <input value={form.treatment} onChange={set('treatment')} placeholder="Trajtimi" className="w-full px-3 py-2 border border-gray-300 rounded-lg text-sm focus:ring-2 focus:ring-primary-500 outline-none" />
        <input value={form.prescription} onChange={set('prescription')} placeholder="Receta" className="w-full px-3 py-2 border border-gray-300 rounded-lg text-sm focus:ring-2 focus:ring-primary-500 outline-none" />
        <textarea value={form.description} onChange={set('description')} placeholder="Shënime shtesë" rows={2} className="w-full px-3 py-2 border border-gray-300 rounded-lg text-sm focus:ring-2 focus:ring-primary-500 outline-none resize-none" />
        <div className="grid grid-cols-2 gap-3">
          <input type="number" value={form.cost} onChange={set('cost')} placeholder="Kostoja (€)" className="w-full px-3 py-2 border border-gray-300 rounded-lg text-sm focus:ring-2 focus:ring-primary-500 outline-none" />
          <select value={form.is_paid} onChange={set('is_paid')} className="w-full px-3 py-2 border border-gray-300 rounded-lg text-sm focus:ring-2 focus:ring-primary-500 outline-none">
            <option value="0">Pa Paguar</option>
            <option value="1">Paguar</option>
          </select>
        </div>
        <div className="flex gap-2">
          <button type="button" onClick={onClose} className="flex-1 py-2 border border-gray-300 rounded-lg text-sm">Anulo</button>
          <button type="submit" disabled={loading} className="flex-1 bg-primary-600 text-white py-2 rounded-lg text-sm disabled:bg-primary-400">
            {loading ? 'Duke ruajtur...' : 'Shto Rekordin'}
          </button>
        </div>
      </form>
    </div>
  );
}
