'use client';

import React, { useState, useEffect } from 'react';
import { Navbar } from '@/components/ui/Navbar';
import { StatCard } from '@/components/ui/StatCard';
import { Badge, StatusBadge } from '@/components/ui/Badge';
import { Modal } from '@/components/ui/Modal';
import { Toast, ToastMessage } from '@/components/ui/Toast';
import { AuthCard } from '@/components/ui/AuthCard';
import { QrCertificateModal } from '@/components/qr/QrCertificateModal';
import { formatINR, formatDate } from '@/lib/utils';
import { useTranslation } from '@/lib/i18n';
import {
  Check,
  CheckCircle2,
  MapPin,
  QrCode,
  Download,
} from 'lucide-react';

const API_BASE = process.env.NEXT_PUBLIC_API_URL || 'http://localhost:8001/api/v1';

interface Farmer {
  id: number;
  farmer_id: string;
  full_name: string;
  phone_number: string;
  village: string;
  district: string;
  state: string;
}

interface Harvest {
  id: number;
  harvest_id: string;
  farmer_id: number;
  farmer_name: string;
  farm_name: string;
  crop_name: string;
  variety: string;
  quantity: number;
  measurement_unit: string;
  harvest_date: string;
  latitude: number | null;
  longitude: number | null;
  status: string;
  quality_grade: string | null;
  allocated_quantity: number;
  available_quantity: number;
  notes: string | null;
}

interface Batch {
  id: number;
  batch_id: string;
  fpo_name?: string | null;
  crop_name: string;
  variety: string;
  total_quantity: number;
  measurement_unit: string;
  quality_grade: string;
  status: string;
  public_trace_token: string;
  public_trace_url: string;
  qr_code_id?: string | null;
  qr_status?: string | null;
  qr_scan_count?: number;
  created_at: string;
}

interface PurchaseOrder {
  id: number;
  order_id: string;
  buyer_name: string;
  batch_code: string;
  crop_name: string;
  requested_quantity: number;
  agreed_price_per_unit: number;
  total_amount: number;
  delivery_status: string;
  delivery_notes: string | null;
  carrier_name?: string | null;
  vehicle_number?: string | null;
  waybill_number?: string | null;
  destination_address?: string | null;
  order_date: string;
}

interface PaymentRecord {
  id: number;
  payment_id: string;
  order_id: number;
  amount: number;
  status: string;
  payment_method: string;
  transaction_ref: string | null;
  bank_statement_ref: string | null;
  reconciliation_notes: string | null;
  reconciled_at: string | null;
  disbursed_to_farmers: boolean;
  created_at: string;
}

export default function FpoPortal() {
  const { t } = useTranslation();
  const [token, setToken] = useState<string | null>(null);
  const [currentUser, setCurrentUser] = useState<{ full_name: string; role: string } | null>(null);
  const [activeTab, setActiveTab] = useState<'overview' | 'farmers' | 'harvests' | 'batches' | 'orders' | 'payments'>('overview');

  const [loading, setLoading] = useState(false);
  const [authError, setAuthError] = useState<string | null>(null);
  const [toast, setToast] = useState<ToastMessage | null>(null);

  const [farmers, setFarmers] = useState<Farmer[]>([]);
  const [harvests, setHarvests] = useState<Harvest[]>([]);
  const [batches, setBatches] = useState<Batch[]>([]);
  const [orders, setOrders] = useState<PurchaseOrder[]>([]);
  const [payments, setPayments] = useState<PaymentRecord[]>([]);

  const [selectedHarvestForVerify, setSelectedHarvestForVerify] = useState<Harvest | null>(null);
  const [verificationGrade, setVerificationGrade] = useState('Grade A Premium');
  const [verificationRemarks, setVerificationRemarks] = useState('');

  const [batchCrop, setBatchCrop] = useState('Soybean');
  const [batchVariety, setBatchVariety] = useState('JS-335 Certified Stock');
  const [batchGrade, setBatchGrade] = useState('Grade A Premium');
  const [selectedAllocations, setSelectedAllocations] = useState<{ [harvestId: number]: number }>({});
  const [selectedBatchForQr, setSelectedBatchForQr] = useState<Batch | null>(null);

  const [selectedOrderForDispatch, setSelectedOrderForDispatch] = useState<PurchaseOrder | null>(null);
  const [carrierName, setCarrierName] = useState('Kisan Logistics Transport');
  const [vehicleNumber, setVehicleNumber] = useState('MH-12-Q-4521');
  const [waybillNumber, setWaybillNumber] = useState('');
  const [dispatchNotes, setDispatchNotes] = useState('Dispatched from central aggregation warehouse.');

  const [selectedPaymentForReconcile, setSelectedPaymentForReconcile] = useState<PaymentRecord | null>(null);
  const [bankStatementRef, setBankStatementRef] = useState('');
  const [reconciliationNotes, setReconciliationNotes] = useState('Bank account statement matched and cleared.');

  useEffect(() => {
    const savedToken = typeof window !== 'undefined' ? localStorage.getItem('kp_fpo_token') || localStorage.getItem('kp_token') : null;
    const savedRole = typeof window !== 'undefined' ? localStorage.getItem('kp_role') : null;
    if (savedToken && (savedRole === 'FPO' || savedRole === 'ADMIN')) {
      setToken(savedToken);
      setCurrentUser({
        full_name: localStorage.getItem('kp_user_name') || 'Rajesh Kulkarni (FPO Admin)',
        role: savedRole,
      });
      loadAllData(savedToken);
    }
  }, []);

  async function handleLogin(phone: string, pass: string) {
    setLoading(true);
    setAuthError(null);
    try {
      const res = await fetch(`${API_BASE}/auth/login`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ phone_number: phone.trim(), password: pass.trim() }),
      });
      const data = await res.json();
      if (res.ok && data.access_token) {
        if (data.role !== 'FPO' && data.role !== 'ADMIN') {
          setAuthError(t('auth.accessDeniedFpo'));
          return;
        }
        setToken(data.access_token);
        setCurrentUser({ full_name: data.full_name || 'Rajesh Kulkarni', role: data.role });
        localStorage.setItem('kp_token', data.access_token);
        localStorage.setItem('kp_fpo_token', data.access_token);
        localStorage.setItem('kp_role', data.role);
        localStorage.setItem('kp_user_name', data.full_name || 'Rajesh Kulkarni');
        await loadAllData(data.access_token);
        setToast({ type: 'success', text: t('fpo.loginSuccess') });
      } else {
        setAuthError(data.detail || t('auth.invalidCredentials'));
      }
    } catch {
      setAuthError(t('auth.connectionFailed'));
    } finally {
      setLoading(false);
    }
  }

  function handleLogout() {
    localStorage.removeItem('kp_token');
    localStorage.removeItem('kp_fpo_token');
    localStorage.removeItem('kp_role');
    localStorage.removeItem('kp_user_name');
    setToken(null);
    setCurrentUser(null);
    setFarmers([]);
    setHarvests([]);
    setBatches([]);
    setOrders([]);
    setPayments([]);
  }

  async function loadAllData(authToken: string) {
    setLoading(true);
    try {
      const headers = { Authorization: `Bearer ${authToken}` };

      const [farmersRes, harvestsRes, batchesRes, ordersRes, paymentsRes] = await Promise.all([
        fetch(`${API_BASE}/farmers/`, { headers }).then((r) => (r.ok ? r.json() : [])),
        fetch(`${API_BASE}/harvests/`, { headers }).then((r) => (r.ok ? r.json() : [])),
        fetch(`${API_BASE}/batches/`, { headers }).then((r) => (r.ok ? r.json() : [])),
        fetch(`${API_BASE}/orders/`, { headers }).then((r) => (r.ok ? r.json() : [])),
        fetch(`${API_BASE}/payments/`, { headers }).then((r) => (r.ok ? r.json() : [])),
      ]);

      if (Array.isArray(farmersRes)) setFarmers(farmersRes);
      if (Array.isArray(harvestsRes)) setHarvests(harvestsRes);
      if (Array.isArray(batchesRes)) {
        setBatches(batchesRes);
        setSelectedBatchForQr((prev) =>
          prev ? batchesRes.find((b: Batch) => b.id === prev.id) || null : null
        );
      }
      if (Array.isArray(ordersRes)) setOrders(ordersRes);
      if (Array.isArray(paymentsRes)) setPayments(paymentsRes);
    } catch (e: any) {
      setToast({ type: 'error', text: e.message || 'Error loading FPO operational data.' });
    } finally {
      setLoading(false);
    }
  }

  async function handleVerifySubmit(approved: boolean) {
    if (!selectedHarvestForVerify || !token) return;
    try {
      const res = await fetch(`${API_BASE}/harvests/${selectedHarvestForVerify.id}/verify`, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
          Authorization: `Bearer ${token}`,
        },
        body: JSON.stringify({
          approved,
          quality_grade: verificationGrade,
          verification_remarks:
            verificationRemarks ||
            (approved ? 'Verified on-site by FPO field inspector.' : 'Rejected due to grain defect.'),
        }),
      });
      if (res.ok) {
        setToast({
          type: 'success',
          text: t('fpo.msgHarvestVerified', {
            id: selectedHarvestForVerify.harvest_id,
            status: approved ? t('status.VERIFIED') : t('status.REJECTED'),
          }),
        });
        setSelectedHarvestForVerify(null);
        await loadAllData(token);
      } else {
        const data = await res.json();
        setToast({ type: 'error', text: data.detail || 'Failed to update harvest verification.' });
      }
    } catch (e: any) {
      setToast({ type: 'error', text: e.message });
    }
  }

  async function handleCreateBatch() {
    if (!token) return;
    const allocations = Object.entries(selectedAllocations)
      .filter(([_, qty]) => qty > 0)
      .map(([id, qty]) => ({ harvest_id: parseInt(id), quantity: qty }));

    if (allocations.length === 0) {
      setToast({ type: 'warning', text: t('fpo.msgAllocateWarning') });
      return;
    }

    try {
      const res = await fetch(`${API_BASE}/batches/`, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
          Authorization: `Bearer ${token}`,
        },
        body: JSON.stringify({
          crop_name: batchCrop,
          variety: batchVariety,
          quality_grade: batchGrade,
          measurement_unit: 'Quintals',
          allocations,
        }),
      });
      const data = await res.json();
      if (res.ok) {
        setToast({
          type: 'success',
          text: t('fpo.msgBatchCreated', { id: data.batch_id }),
        });
        setSelectedAllocations({});
        setSelectedBatchForQr(data);
        await loadAllData(token);
      } else {
        setToast({ type: 'error', text: data.detail || 'Failed to create batch.' });
      }
    } catch (e: any) {
      setToast({ type: 'error', text: e.message });
    }
  }

  async function handleDispatchConsignment() {
    if (!selectedOrderForDispatch || !token) return;
    try {
      const res = await fetch(`${API_BASE}/orders/${selectedOrderForDispatch.id}/dispatch`, {
        method: 'PUT',
        headers: {
          'Content-Type': 'application/json',
          Authorization: `Bearer ${token}`,
        },
        body: JSON.stringify({
          carrier_name: carrierName || 'Kisan Logistics Transport',
          vehicle_number: vehicleNumber || 'MH-12-Q-4521',
          waybill_number: waybillNumber || `WB-${Date.now().toString().slice(-6)}`,
          delivery_notes: dispatchNotes || 'Dispatched from central aggregation warehouse.',
        }),
      });
      if (res.ok) {
        setToast({
          type: 'success',
          text: t('fpo.msgOrderDispatched', { id: selectedOrderForDispatch.order_id }),
        });
        setSelectedOrderForDispatch(null);
        await loadAllData(token);
      } else {
        const data = await res.json();
        setToast({ type: 'error', text: data.detail || 'Dispatch failed' });
      }
    } catch (e: any) {
      setToast({ type: 'error', text: e.message });
    }
  }

  async function handleReconcilePayment() {
    if (!selectedPaymentForReconcile || !token) return;
    try {
      const res = await fetch(`${API_BASE}/payments/reconcile`, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
          Authorization: `Bearer ${token}`,
        },
        body: JSON.stringify({
          payment_id: selectedPaymentForReconcile.id,
          bank_statement_ref: bankStatementRef || `BANK-REF-${Date.now().toString().slice(-6)}`,
          reconciliation_notes: reconciliationNotes || 'Bank account statement matched and cleared.',
        }),
      });
      if (res.ok) {
        setToast({
          type: 'success',
          text: t('fpo.msgPaymentReconciled', { id: selectedPaymentForReconcile.payment_id }),
        });
        setSelectedPaymentForReconcile(null);
        await loadAllData(token);
      } else {
        const data = await res.json();
        setToast({ type: 'error', text: data.detail || 'Reconciliation failed' });
      }
    } catch (e: any) {
      setToast({ type: 'error', text: e.message });
    }
  }

  async function handleDisburseFarmers(orderId: number) {
    if (!token) return;
    try {
      const res = await fetch(`${API_BASE}/payments/disburse-farmers`, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
          Authorization: `Bearer ${token}`,
        },
        body: JSON.stringify({
          order_id: orderId,
          fpo_commission_pct: 2.5,
          disbursements: [
            {
              farmer_id: 1,
              farmer_name: 'Ramesh Pawar',
              allocated_quantity: 40.0,
              rate_per_unit: 4850.0,
              disbursement_amount: 189150.0,
            },
          ],
        }),
      });
      if (res.ok) {
        setToast({ type: 'success', text: t('fpo.msgFarmersDisbursed') });
        await loadAllData(token);
      } else {
        const data = await res.json();
        setToast({ type: 'error', text: data.detail || 'Disbursement failed' });
      }
    } catch (e: any) {
      setToast({ type: 'error', text: e.message });
    }
  }

  const pendingHarvests = harvests.filter((h) => h.status === 'SUBMITTED' || h.status === 'UNDER_REVIEW');
  const verifiedHarvests = harvests.filter((h) => h.status === 'VERIFIED');
  const totalAllocatedBatchQty = Object.values(selectedAllocations).reduce((sum, val) => sum + (val || 0), 0);

  if (!token) {
    return (
      <AuthCard
        title={t('fpo.loginTitle')}
        subtitle={t('fpo.loginSubtitle')}
        roleBadgeText={t('fpo.roleBadge')}
        roleIconText="FPO"
        accent="emerald"
        demoCredentials={{ phone: '9876543200', pass: 'Password@123', label: t('fpo.demoLabel') }}
        onSubmit={handleLogin}
        error={authError}
        loading={loading}
      />
    );
  }

  return (
    <div className="min-h-screen bg-slate-50 flex flex-col">
      <Navbar
        portalName={t('fpo.portalName')}
        portalSubtitle={t('fpo.portalSubtitle')}
        portalBadge="FPO"
        userFullName={currentUser?.full_name}
        userRole={t('fpo.roleLabel')}
        onLogout={handleLogout}
        headerColorClass="bg-emerald-800"
      />

      {/* Navigation Tabs */}
      <div className="bg-white border-b border-slate-200">
        <div className="max-w-7xl mx-auto px-6 flex items-center justify-between">
          <div className="flex space-x-8 overflow-x-auto no-scrollbar">
            {[
              { id: 'overview', label: t('fpo.tabOverview') },
              { id: 'farmers', label: t('fpo.tabFarmers') },
              {
                id: 'harvests',
                label: t('fpo.tabHarvests'),
                badge: pendingHarvests.length > 0 ? t('fpo.pendingBadge', { count: pendingHarvests.length }) : null,
              },
              { id: 'batches', label: t('fpo.tabBatches') },
              { id: 'orders', label: t('fpo.tabOrders') },
              { id: 'payments', label: t('fpo.tabPayments') },
            ].map((tab) => (
              <button
                key={tab.id}
                onClick={() => {
                  setActiveTab(tab.id as any);
                  setToast(null);
                }}
                className={`py-4 text-sm font-semibold border-b-2 transition flex items-center gap-2 whitespace-nowrap ${
                  activeTab === tab.id
                    ? 'border-emerald-600 text-emerald-800'
                    : 'border-transparent text-slate-500 hover:text-slate-800'
                }`}
              >
                <span>{tab.label}</span>
                {tab.badge && (
                  <span className="bg-amber-100 text-amber-800 text-xs px-2 py-0.5 rounded-full font-bold">
                    {tab.badge}
                  </span>
                )}
              </button>
            ))}
          </div>

          <button
            onClick={() => token && loadAllData(token)}
            disabled={loading}
            className="hidden sm:inline-flex items-center text-xs text-slate-600 hover:text-slate-900 border border-slate-200 px-3 py-1.5 rounded-lg hover:bg-slate-50 transition font-medium"
          >
            {loading ? t('common.refreshing') : t('common.refresh')}
          </button>
        </div>
      </div>

      {/* Main Content Area */}
      <main className="max-w-7xl mx-auto px-6 py-8 flex-1 w-full space-y-6">
        <Toast message={toast} onClose={() => setToast(null)} />

        {/* TAB 1: OVERVIEW */}
        {activeTab === 'overview' && (
          <div className="space-y-6 animate-in fade-in duration-150">
            <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-5 gap-4">
              <StatCard
                label={t('fpo.kpiFarmers')}
                value={`${farmers.length}`}
                subtext={t('fpo.kpiFarmersSub')}
                accent="slate"
              />
              <StatCard
                label={t('fpo.kpiQueue')}
                value={`${pendingHarvests.length}`}
                subtext={t('fpo.kpiQueueSub')}
                accent="amber"
                badge={pendingHarvests.length > 0 ? t('fpo.kpiActionReq') : undefined}
              />
              <StatCard
                label={t('fpo.kpiBatches')}
                value={`${batches.length}`}
                subtext={t('fpo.kpiBatchesSub')}
                accent="emerald"
              />
              <StatCard
                label={t('fpo.kpiOrders')}
                value={`${orders.length}`}
                subtext={t('fpo.kpiOrdersSub')}
                accent="blue"
              />
              <StatCard
                label={t('fpo.kpiPayments')}
                value={`${payments.length}`}
                subtext={t('fpo.kpiPaymentsSub')}
                accent="purple"
              />
            </div>

            <div className="bg-emerald-900 text-white rounded-3xl p-6 sm:p-8 shadow-sm">
              <div className="flex items-center gap-2 mb-2">
                <span className="w-2.5 h-2.5 rounded-full bg-emerald-400 animate-pulse"></span>
                <span className="text-3xs uppercase tracking-widest font-extrabold text-emerald-400">
                  {t('fpo.workflowTag')}
                </span>
              </div>
              <h3 className="text-xl sm:text-2xl font-extrabold tracking-tight">
                {t('fpo.workflowTitle')}
              </h3>

              <div className="grid grid-cols-1 md:grid-cols-4 gap-4 mt-6 text-xs text-slate-800">
                <div className="bg-white rounded-2xl p-4 shadow-2xs border border-emerald-100 flex flex-col justify-between">
                  <div>
                    <span className="text-emerald-800 font-extrabold text-sm block">{t('fpo.wf1Title')}</span>
                    <p className="mt-1 text-slate-600">{t('fpo.wf1Desc')}</p>
                  </div>
                  <span className="mt-3 text-3xs font-mono font-bold text-slate-400 uppercase">Android Native</span>
                </div>

                <div className="bg-white rounded-2xl p-4 shadow-2xs border border-emerald-100 flex flex-col justify-between">
                  <div>
                    <span className="text-emerald-800 font-extrabold text-sm block">{t('fpo.wf2Title')}</span>
                    <p className="mt-1 text-slate-600">{t('fpo.wf2Desc')}</p>
                  </div>
                  <span className="mt-3 text-3xs font-mono font-bold text-slate-400 uppercase">FPO Agronomist</span>
                </div>

                <div className="bg-white rounded-2xl p-4 shadow-2xs border border-emerald-100 flex flex-col justify-between">
                  <div>
                    <span className="text-emerald-800 font-extrabold text-sm block">{t('fpo.wf3Title')}</span>
                    <p className="mt-1 text-slate-600">{t('fpo.wf3Desc')}</p>
                  </div>
                  <span className="mt-3 text-3xs font-mono font-bold text-slate-400 uppercase">Cryptographic Anchor</span>
                </div>

                <div className="bg-white rounded-2xl p-4 shadow-2xs border border-emerald-100 flex flex-col justify-between">
                  <div>
                    <span className="text-emerald-800 font-extrabold text-sm block">{t('fpo.wf4Title')}</span>
                    <p className="mt-1 text-slate-600">{t('fpo.wf4Desc')}</p>
                  </div>
                  <span className="mt-3 text-3xs font-mono font-bold text-slate-400 uppercase">Direct Bank Payout</span>
                </div>
              </div>
            </div>
          </div>
        )}

        {/* TAB 2: FARMERS */}
        {activeTab === 'farmers' && (
          <div className="bg-white rounded-3xl border border-slate-200 shadow-xs overflow-hidden animate-in fade-in duration-150">
            <div className="p-5 sm:p-6 border-b border-slate-100 flex justify-between items-center bg-slate-50/50">
              <div>
                <h3 className="font-extrabold text-base sm:text-lg text-slate-900">{t('fpo.farmersTitle')}</h3>
                <p className="text-xs text-slate-500 mt-0.5">{t('fpo.farmersDesc')}</p>
              </div>
              <span className="text-xs font-bold bg-slate-100 px-3 py-1 rounded-full text-slate-600">
                {t('fpo.totalMembers', { count: farmers.length })}
              </span>
            </div>

            <div className="overflow-x-auto">
              <table className="w-full text-left text-sm text-slate-600">
                <thead className="bg-slate-50 text-3xs font-bold uppercase tracking-wider text-slate-500 border-b border-slate-100">
                  <tr>
                    <th className="px-6 py-3.5">{t('fpo.colFarmerId')}</th>
                    <th className="px-6 py-3.5">{t('fpo.colFullName')}</th>
                    <th className="px-6 py-3.5">{t('fpo.colPhone')}</th>
                    <th className="px-6 py-3.5">{t('fpo.colVillage')}</th>
                    <th className="px-6 py-3.5">{t('fpo.colDistrictState')}</th>
                    <th className="px-6 py-3.5">{t('fpo.colMembership')}</th>
                  </tr>
                </thead>
                <tbody className="divide-y divide-slate-100 text-xs">
                  {farmers.map((f) => (
                    <tr key={f.id} className="hover:bg-slate-50/80 transition-colors">
                      <td className="px-6 py-4 font-mono font-bold text-emerald-800 text-xs">{f.farmer_id}</td>
                      <td className="px-6 py-4 font-bold text-slate-900">{f.full_name}</td>
                      <td className="px-6 py-4 font-mono text-slate-700">{f.phone_number}</td>
                      <td className="px-6 py-4 font-medium text-slate-800">{f.village}</td>
                      <td className="px-6 py-4 text-slate-600">{f.district}, {f.state}</td>
                      <td className="px-6 py-4"><StatusBadge status="ACTIVE" /></td>
                    </tr>
                  ))}
                  {farmers.length === 0 && (
                    <tr>
                      <td colSpan={6} className="text-center py-12 text-slate-400">{t('fpo.noFarmers')}</td>
                    </tr>
                  )}
                </tbody>
              </table>
            </div>
          </div>
        )}

        {/* TAB 3: HARVESTS & QUALITY */}
        {activeTab === 'harvests' && (
          <div className="space-y-6 animate-in fade-in duration-150">
            <div className="bg-white rounded-3xl border border-slate-200 shadow-xs overflow-hidden">
              <div className="p-5 sm:p-6 border-b border-slate-100 flex justify-between items-center bg-amber-50/50">
                <div>
                  <h3 className="font-extrabold text-base sm:text-lg text-slate-900">{t('fpo.queueTitle')}</h3>
                  <p className="text-xs text-slate-500 mt-0.5">{t('fpo.queueDesc')}</p>
                </div>
                <span className="text-xs font-bold bg-amber-100 text-amber-900 px-3 py-1 rounded-full border border-amber-200">
                  {t('fpo.awaitingInspection', { count: pendingHarvests.length })}
                </span>
              </div>

              {pendingHarvests.length === 0 ? (
                <div className="p-12 text-center text-sm text-slate-500">
                  <div className="w-12 h-12 rounded-2xl bg-emerald-50 text-emerald-700 flex items-center justify-center mx-auto mb-3">
                    <CheckCircle2 className="w-6 h-6" />
                  </div>
                  <p className="font-bold text-slate-800">{t('fpo.queueClearTitle')}</p>
                  <p className="text-xs text-slate-400 mt-1">{t('fpo.queueClearDesc')}</p>
                </div>
              ) : (
                <div className="divide-y divide-slate-100">
                  {pendingHarvests.map((h) => (
                    <div
                      key={h.id}
                      className="p-6 hover:bg-slate-50/80 flex flex-col md:flex-row justify-between items-start md:items-center gap-4 transition"
                    >
                      <div>
                        <div className="flex items-center gap-2">
                          <span className="font-mono text-xs font-bold text-emerald-800">{h.harvest_id}</span>
                          <StatusBadge status="UNDER_REVIEW" />
                        </div>
                        <h4 className="text-base font-extrabold text-slate-900 mt-1">
                          {h.crop_name} {h.variety ? `(${h.variety})` : ''} —{' '}
                          <span className="text-emerald-700">{h.quantity} {h.measurement_unit}</span>
                        </h4>
                        <p className="text-xs text-slate-500 mt-0.5">
                          <strong className="text-slate-800 font-bold">{h.farmer_name}</strong> • {h.farm_name}
                        </p>
                        {h.latitude && h.longitude && (
                          <p className="text-3xs text-slate-500 mt-1 font-mono flex items-center gap-1">
                            <MapPin className="w-3 h-3 text-emerald-600 inline shrink-0" />
                            <span>GPS: {h.latitude.toFixed(4)}, {h.longitude.toFixed(4)}</span>
                          </p>
                        )}
                        {h.notes && (
                          <p className="text-xs text-slate-600 bg-slate-50 p-2 rounded-xl mt-2 italic border border-slate-200">
                            &ldquo;{h.notes}&rdquo;
                          </p>
                        )}
                      </div>

                      <button
                        onClick={() => {
                          setSelectedHarvestForVerify(h);
                          setVerificationGrade('Grade A Premium');
                          setVerificationRemarks('Verified on-site by FPO field inspector. Clean moisture under 11%.');
                        }}
                        className="px-4 py-2.5 rounded-xl bg-emerald-700 hover:bg-emerald-800 text-white font-bold text-xs transition shadow-2xs"
                      >
                        {t('fpo.inspectGradeBtn')}
                      </button>
                    </div>
                  ))}
                </div>
              )}
            </div>

            <div className="bg-white rounded-3xl border border-slate-200 shadow-xs overflow-hidden">
              <div className="p-5 sm:p-6 border-b border-slate-100 bg-slate-50/50 flex justify-between items-center">
                <div>
                  <h3 className="font-extrabold text-base sm:text-lg text-slate-900">{t('fpo.verifiedPoolTitle')}</h3>
                  <p className="text-xs text-slate-500 mt-0.5">{t('fpo.verifiedPoolDesc')}</p>
                </div>
                <span className="text-xs font-bold bg-emerald-100 text-emerald-800 px-3 py-1 rounded-full">
                  {t('fpo.certifiedRecords', { count: verifiedHarvests.length })}
                </span>
              </div>

              <div className="overflow-x-auto">
                <table className="w-full text-left text-sm text-slate-600">
                  <thead className="bg-slate-50 text-3xs font-bold uppercase tracking-wider text-slate-500 border-b border-slate-100">
                    <tr>
                      <th className="px-6 py-3.5">{t('fpo.colHarvestId')}</th>
                      <th className="px-6 py-3.5">{t('fpo.colFarmerPlot')}</th>
                      <th className="px-6 py-3.5">{t('fpo.colCropVariety')}</th>
                      <th className="px-6 py-3.5">{t('fpo.colGrade')}</th>
                      <th className="px-6 py-3.5">{t('fpo.colTotalQty')}</th>
                      <th className="px-6 py-3.5">{t('fpo.colAvailableBatch')}</th>
                      <th className="px-6 py-3.5">{t('fpo.colAllocStatus')}</th>
                    </tr>
                  </thead>
                  <tbody className="divide-y divide-slate-100 text-xs">
                    {verifiedHarvests.map((h) => (
                      <tr key={h.id} className="hover:bg-slate-50/80 transition-colors">
                        <td className="px-6 py-4 font-mono font-bold text-emerald-800">{h.harvest_id}</td>
                        <td className="px-6 py-4">
                          <p className="font-bold text-slate-900">{h.farmer_name}</p>
                          <p className="text-3xs text-slate-400">{h.farm_name}</p>
                        </td>
                        <td className="px-6 py-4 font-semibold text-slate-800">
                          {h.crop_name} {h.variety ? `(${h.variety})` : ''}
                        </td>
                        <td className="px-6 py-4"><StatusBadge status={h.quality_grade || 'Grade A'} /></td>
                        <td className="px-6 py-4 font-bold text-slate-900">{h.quantity} {h.measurement_unit}</td>
                        <td className="px-6 py-4 font-bold text-emerald-700">{h.available_quantity} {h.measurement_unit}</td>
                        <td className="px-6 py-4">
                          {h.allocated_quantity > 0 ? (
                            <Badge variant="purple">{h.allocated_quantity} {t('common.qtl')}</Badge>
                          ) : (
                            <Badge variant="outline">{t('fpo.unallocated')}</Badge>
                          )}
                        </td>
                      </tr>
                    ))}
                    {verifiedHarvests.length === 0 && (
                      <tr>
                        <td colSpan={7} className="text-center py-12 text-slate-400">{t('fpo.noVerifiedHarvests')}</td>
                      </tr>
                    )}
                  </tbody>
                </table>
              </div>
            </div>
          </div>
        )}

        {/* TAB 4: BATCH AGGREGATION & QR */}
        {activeTab === 'batches' && (
          <div className="space-y-6 animate-in fade-in duration-150">
            <div className="bg-white rounded-3xl border border-slate-200 p-6 sm:p-8 shadow-xs">
              <div className="mb-6">
                <span className="text-3xs uppercase tracking-widest font-extrabold text-emerald-700 bg-emerald-50 px-2.5 py-1 rounded-full border border-emerald-200">
                  {t('fpo.consolidationTag')}
                </span>
                <h3 className="text-lg sm:text-xl font-extrabold text-slate-900 mt-2">{t('fpo.createBatchTitle')}</h3>
                <p className="text-xs text-slate-500 mt-0.5">{t('fpo.createBatchDesc')}</p>
              </div>

              <div className="grid grid-cols-1 sm:grid-cols-3 gap-4 mb-6">
                <div>
                  <label className="block text-3xs font-bold uppercase tracking-wider text-slate-700 mb-1.5">
                    {t('fpo.cropNameLabel')}
                  </label>
                  <input
                    type="text"
                    value={batchCrop}
                    onChange={(e) => setBatchCrop(e.target.value)}
                    className="w-full text-xs border border-slate-300 rounded-xl px-3.5 py-2.5 outline-none focus:ring-2 focus:ring-emerald-500"
                  />
                </div>
                <div>
                  <label className="block text-3xs font-bold uppercase tracking-wider text-slate-700 mb-1.5">
                    {t('fpo.varietyLabel')}
                  </label>
                  <input
                    type="text"
                    value={batchVariety}
                    onChange={(e) => setBatchVariety(e.target.value)}
                    className="w-full text-xs border border-slate-300 rounded-xl px-3.5 py-2.5 outline-none focus:ring-2 focus:ring-emerald-500"
                  />
                </div>
                <div>
                  <label className="block text-3xs font-bold uppercase tracking-wider text-slate-700 mb-1.5">
                    {t('fpo.gradeLabel')}
                  </label>
                  <select
                    value={batchGrade}
                    onChange={(e) => setBatchGrade(e.target.value)}
                    className="w-full text-xs border border-slate-300 rounded-xl px-3.5 py-2.5 outline-none focus:ring-2 focus:ring-emerald-500 bg-white"
                  >
                    <option value="Grade A Premium">{t('status.Grade A Premium')}</option>
                    <option value="Grade A Standard">{t('status.Grade A Standard')}</option>
                    <option value="Grade B">{t('status.Grade B')}</option>
                  </select>
                </div>
              </div>

              <div className="border border-slate-200 rounded-2xl overflow-hidden mb-6">
                <div className="p-4 bg-slate-50 border-b border-slate-200 flex justify-between items-center">
                  <span className="text-xs font-bold text-slate-700">{t('fpo.selectAllocations')}</span>
                  <span className="text-xs font-extrabold text-emerald-800">
                    {t('fpo.totalSelectedVolume', { qty: totalAllocatedBatchQty.toFixed(2) })}
                  </span>
                </div>

                <div className="overflow-x-auto">
                  <table className="w-full text-left text-xs text-slate-600">
                    <thead className="bg-slate-50/50 text-3xs font-bold uppercase tracking-wider text-slate-500 border-b border-slate-100">
                      <tr>
                        <th className="px-4 py-3">{t('fpo.colHarvestId')}</th>
                        <th className="px-4 py-3">{t('fpo.colContributingFarmer')}</th>
                        <th className="px-4 py-3">{t('fpo.colCrop')}</th>
                        <th className="px-4 py-3">{t('fpo.colAvailable')}</th>
                        <th className="px-4 py-3 text-right">{t('fpo.colAllocateQty')}</th>
                      </tr>
                    </thead>
                    <tbody className="divide-y divide-slate-100">
                      {verifiedHarvests
                        .filter((h) => h.available_quantity > 0)
                        .map((h) => (
                          <tr key={h.id} className="hover:bg-slate-50">
                            <td className="px-4 py-3 font-mono font-bold text-emerald-800">{h.harvest_id}</td>
                            <td className="px-4 py-3 font-semibold text-slate-800">{h.farmer_name}</td>
                            <td className="px-4 py-3">{h.crop_name} ({h.quality_grade || 'Grade A'})</td>
                            <td className="px-4 py-3 font-bold text-slate-900">{h.available_quantity} {h.measurement_unit}</td>
                            <td className="px-4 py-3 text-right">
                              <input
                                type="number"
                                min={0}
                                max={h.available_quantity}
                                step={1}
                                value={selectedAllocations[h.id] ?? ''}
                                placeholder="0.00"
                                onChange={(e) => {
                                  const val = parseFloat(e.target.value) || 0;
                                  setSelectedAllocations((prev) => ({
                                    ...prev,
                                    [h.id]: Math.min(h.available_quantity, Math.max(0, val)),
                                  }));
                                }}
                                className="w-24 text-right text-xs border border-slate-300 rounded-lg px-2.5 py-1.5 font-bold outline-none focus:ring-2 focus:ring-emerald-500"
                              />
                            </td>
                          </tr>
                        ))}
                    </tbody>
                  </table>
                </div>
              </div>

              <div className="flex justify-end">
                <button
                  type="button"
                  onClick={handleCreateBatch}
                  disabled={totalAllocatedBatchQty <= 0}
                  className="px-6 py-3 rounded-xl bg-emerald-700 hover:bg-emerald-800 text-white font-extrabold text-xs transition shadow-xs disabled:opacity-50"
                >
                  {t('fpo.anchorBatchBtn', { qty: totalAllocatedBatchQty.toFixed(1) })}
                </button>
              </div>
            </div>

            <div className="bg-white rounded-3xl border border-slate-200 shadow-xs overflow-hidden">
              <div className="p-5 sm:p-6 border-b border-slate-100 bg-slate-50/50 flex justify-between items-center">
                <div>
                  <h3 className="font-extrabold text-base sm:text-lg text-slate-900">{t('fpo.activeBatchesTitle')}</h3>
                  <p className="text-xs text-slate-500 mt-0.5">{t('fpo.activeBatchesDesc')}</p>
                </div>
                <span className="text-xs font-bold bg-slate-100 px-3 py-1 rounded-full text-slate-600">
                  {batches.length}
                </span>
              </div>

              <div className="overflow-x-auto">
                <table className="w-full text-left text-sm text-slate-600">
                  <thead className="bg-slate-50 text-3xs font-bold uppercase tracking-wider text-slate-500 border-b border-slate-100">
                    <tr>
                      <th className="px-6 py-3.5">{t('fpo.colBatchPassport')}</th>
                      <th className="px-6 py-3.5">{t('fpo.colCropVariety')}</th>
                      <th className="px-6 py-3.5">{t('fpo.colVolume')}</th>
                      <th className="px-6 py-3.5">{t('fpo.colGrade')}</th>
                      <th className="px-6 py-3.5">{t('fpo.colQrStatus')}</th>
                      <th className="px-6 py-3.5">{t('fpo.colCreatedDate')}</th>
                      <th className="px-6 py-3.5 text-right">{t('fpo.colQrTrace')}</th>
                    </tr>
                  </thead>
                  <tbody className="divide-y divide-slate-100 text-xs">
                    {batches.map((b) => (
                      <tr key={b.id} className="hover:bg-slate-50/80 transition-colors">
                        <td className="px-6 py-4 font-mono font-bold text-emerald-800">{b.batch_id}</td>
                        <td className="px-6 py-4 font-semibold text-slate-900">
                          {b.crop_name} <span className="text-slate-500 text-3xs">({b.variety})</span>
                        </td>
                        <td className="px-6 py-4 font-extrabold text-slate-900">{b.total_quantity} {b.measurement_unit}</td>
                        <td className="px-6 py-4"><StatusBadge status={b.quality_grade} /></td>
                        <td className="px-6 py-4">
                          <Badge variant={(b.qr_status || 'ACTIVE') === 'ACTIVE' ? 'success' : 'danger'} dot>
                            {t(`status.${b.qr_status || 'ACTIVE'}`)}
                          </Badge>
                          <span className="block text-3xs text-slate-400 font-mono mt-0.5">
                            {t('fpo.scansCount', { count: b.qr_scan_count ?? 0 })}
                          </span>
                        </td>
                        <td className="px-6 py-4 text-slate-500 font-sans">{formatDate(b.created_at)}</td>
                        <td className="px-6 py-4">
                          <div className="flex flex-wrap items-center justify-end gap-2">
                            <button
                              type="button"
                              onClick={() => setSelectedBatchForQr(b)}
                              className="inline-flex items-center gap-1.5 px-3 py-1.5 rounded-xl bg-emerald-700 hover:bg-emerald-800 text-white font-bold text-3xs transition shadow-2xs"
                            >
                              <QrCode className="w-3.5 h-3.5" />
                              <span>{t('fpo.viewPrintQr')}</span>
                            </button>
                            {(b.qr_status || 'ACTIVE') === 'ACTIVE' && (
                              <a
                                href={`${API_BASE}/trace/${b.public_trace_token}/qr-png?download=1&labeled=1`}
                                download={`kisan-passport-${b.batch_id}-label.png`}
                                className="inline-flex items-center gap-1 px-2.5 py-1.5 rounded-xl bg-slate-100 hover:bg-slate-200 text-slate-800 border border-slate-200 font-bold text-3xs transition"
                              >
                                <Download className="w-3.5 h-3.5" />
                                <span>PNG</span>
                              </a>
                            )}
                            <a
                              href={`/trace/${b.public_trace_token}`}
                              target="_blank"
                              rel="noopener noreferrer"
                              className="inline-flex items-center gap-1 px-2.5 py-1.5 rounded-xl bg-emerald-50 hover:bg-emerald-100 text-emerald-800 border border-emerald-200 font-bold text-3xs transition"
                            >
                              <span>{t('fpo.traceLink')}</span>
                            </a>
                          </div>
                        </td>
                      </tr>
                    ))}
                    {batches.length === 0 && (
                      <tr>
                        <td colSpan={7} className="text-center py-12 text-slate-400">{t('fpo.noBatches')}</td>
                      </tr>
                    )}
                  </tbody>
                </table>
              </div>
            </div>
          </div>
        )}

        {/* TAB 5: ORDERS & LOGISTICS */}
        {activeTab === 'orders' && (
          <div className="bg-white rounded-3xl border border-slate-200 shadow-xs overflow-hidden animate-in fade-in duration-150">
            <div className="p-5 sm:p-6 border-b border-slate-100 flex justify-between items-center bg-slate-50/50">
              <div>
                <h3 className="font-extrabold text-base sm:text-lg text-slate-900">{t('fpo.ordersTitle')}</h3>
                <p className="text-xs text-slate-500 mt-0.5">{t('fpo.ordersDesc')}</p>
              </div>
              <span className="text-xs font-bold bg-slate-100 px-3 py-1 rounded-full text-slate-600">
                {t('fpo.totalOrders', { count: orders.length })}
              </span>
            </div>

            <div className="overflow-x-auto">
              <table className="w-full text-left text-sm text-slate-600">
                <thead className="bg-slate-50 text-3xs font-bold uppercase tracking-wider text-slate-500 border-b border-slate-100">
                  <tr>
                    <th className="px-6 py-3.5">{t('fpo.colOrderId')}</th>
                    <th className="px-6 py-3.5">{t('fpo.colBuyer')}</th>
                    <th className="px-6 py-3.5">{t('fpo.colBatchCode')}</th>
                    <th className="px-6 py-3.5">{t('fpo.colQtyRate')}</th>
                    <th className="px-6 py-3.5">{t('fpo.colTotalAmt')}</th>
                    <th className="px-6 py-3.5">{t('fpo.colDeliveryStatus')}</th>
                    <th className="px-6 py-3.5 text-right">{t('fpo.colLogisticsAction')}</th>
                  </tr>
                </thead>
                <tbody className="divide-y divide-slate-100 text-xs">
                  {orders.map((o) => (
                    <tr key={o.id} className="hover:bg-slate-50/80 transition-colors">
                      <td className="px-6 py-4 font-mono font-bold text-blue-800">{o.order_id}</td>
                      <td className="px-6 py-4 font-bold text-slate-900">{o.buyer_name || 'AgroCorp Ltd'}</td>
                      <td className="px-6 py-4 font-mono text-emerald-800">{o.batch_code}</td>
                      <td className="px-6 py-4">
                        <p className="font-bold text-slate-900">{o.requested_quantity} {t('common.qtl')}</p>
                        <p className="text-3xs text-slate-500">@ ₹{o.agreed_price_per_unit}</p>
                      </td>
                      <td className="px-6 py-4 font-extrabold text-slate-900">{formatINR(o.total_amount)}</td>
                      <td className="px-6 py-4"><StatusBadge status={o.delivery_status} /></td>
                      <td className="px-6 py-4 text-right">
                        {o.delivery_status === 'PENDING' ? (
                          <button
                            onClick={() => {
                              setSelectedOrderForDispatch(o);
                              setWaybillNumber(`WB-${Date.now().toString().slice(-6)}`);
                            }}
                            className="px-3.5 py-1.5 rounded-xl bg-blue-700 hover:bg-blue-800 text-white font-bold text-3xs transition shadow-2xs"
                          >
                            {t('fpo.dispatchBtn')}
                          </button>
                        ) : (
                          <div className="text-right">
                            <span className="text-3xs font-mono text-slate-500 block">
                              {o.carrier_name} • {o.vehicle_number}
                            </span>
                            <span className="text-3xs font-mono font-bold text-blue-700">
                              {o.waybill_number || '—'}
                            </span>
                          </div>
                        )}
                      </td>
                    </tr>
                  ))}
                  {orders.length === 0 && (
                    <tr>
                      <td colSpan={7} className="text-center py-12 text-slate-400">{t('fpo.noOrders')}</td>
                    </tr>
                  )}
                </tbody>
              </table>
            </div>
          </div>
        )}

        {/* TAB 6: SETTLEMENT & RECONCILIATION */}
        {activeTab === 'payments' && (
          <div className="bg-white rounded-3xl border border-slate-200 shadow-xs overflow-hidden animate-in fade-in duration-150">
            <div className="p-5 sm:p-6 border-b border-slate-100 flex justify-between items-center bg-slate-50/50">
              <div>
                <h3 className="font-extrabold text-base sm:text-lg text-slate-900">{t('fpo.paymentsTitle')}</h3>
                <p className="text-xs text-slate-500 mt-0.5">{t('fpo.paymentsDesc')}</p>
              </div>
              <span className="text-xs font-bold bg-slate-100 px-3 py-1 rounded-full text-slate-600">
                {t('fpo.totalPayments', { count: payments.length })}
              </span>
            </div>

            <div className="overflow-x-auto">
              <table className="w-full text-left text-sm text-slate-600">
                <thead className="bg-slate-50 text-3xs font-bold uppercase tracking-wider text-slate-500 border-b border-slate-100">
                  <tr>
                    <th className="px-6 py-3.5">{t('fpo.colPaymentId')}</th>
                    <th className="px-6 py-3.5">{t('fpo.colAssocOrder')}</th>
                    <th className="px-6 py-3.5">{t('fpo.colAmount')}</th>
                    <th className="px-6 py-3.5">{t('fpo.colMethod')}</th>
                    <th className="px-6 py-3.5">{t('fpo.colBankRef')}</th>
                    <th className="px-6 py-3.5">{t('fpo.colStatus')}</th>
                    <th className="px-6 py-3.5 text-right">{t('fpo.colAuditPayout')}</th>
                  </tr>
                </thead>
                <tbody className="divide-y divide-slate-100 text-xs">
                  {payments.map((p) => (
                    <tr key={p.id} className="hover:bg-slate-50/80 transition-colors">
                      <td className="px-6 py-4 font-mono font-bold text-purple-800">{p.payment_id}</td>
                      <td className="px-6 py-4 font-mono text-slate-700">#{p.order_id}</td>
                      <td className="px-6 py-4 font-extrabold text-slate-900">{formatINR(p.amount)}</td>
                      <td className="px-6 py-4 font-medium text-slate-700">{p.payment_method}</td>
                      <td className="px-6 py-4 font-mono text-slate-700">
                        {p.bank_statement_ref ? (
                          <span className="text-emerald-700 font-bold">{p.bank_statement_ref}</span>
                        ) : (
                          <span className="text-slate-400 italic">{t('fpo.unmatched')}</span>
                        )}
                      </td>
                      <td className="px-6 py-4"><StatusBadge status={p.status} /></td>
                      <td className="px-6 py-4 text-right space-x-2">
                        {p.status !== 'RECONCILED' ? (
                          <button
                            onClick={() => {
                              setSelectedPaymentForReconcile(p);
                              setBankStatementRef(`BANK-REF-${Date.now().toString().slice(-6)}`);
                            }}
                            className="px-3.5 py-1.5 rounded-xl bg-purple-700 hover:bg-purple-800 text-white font-bold text-3xs transition shadow-2xs"
                          >
                            {t('fpo.reconcileBtn')}
                          </button>
                        ) : (
                          <button
                            onClick={() => handleDisburseFarmers(p.order_id)}
                            className="px-3.5 py-1.5 rounded-xl bg-emerald-700 hover:bg-emerald-800 text-white font-bold text-3xs transition shadow-2xs inline-flex items-center gap-1"
                          >
                            <span>{t('fpo.disburseBtn')}</span>
                            <Check className="w-3 h-3" />
                          </button>
                        )}
                      </td>
                    </tr>
                  ))}
                  {payments.length === 0 && (
                    <tr>
                      <td colSpan={7} className="text-center py-12 text-slate-400">{t('fpo.noPayments')}</td>
                    </tr>
                  )}
                </tbody>
              </table>
            </div>
          </div>
        )}
      </main>

      {/* MODAL 1: HARVEST VERIFICATION */}
      <Modal
        isOpen={!!selectedHarvestForVerify}
        onClose={() => setSelectedHarvestForVerify(null)}
        title={t('fpo.verifyModalTitle', { id: selectedHarvestForVerify?.harvest_id || '' })}
        description={t('fpo.verifyModalDesc')}
        footer={
          <>
            <button
              onClick={() => handleVerifySubmit(false)}
              className="px-4 py-2 rounded-xl border border-rose-300 text-rose-700 hover:bg-rose-50 text-xs font-bold transition"
            >
              {t('fpo.rejectHarvest')}
            </button>
            <button
              onClick={() => handleVerifySubmit(true)}
              className="px-5 py-2 rounded-xl bg-emerald-700 hover:bg-emerald-800 text-white text-xs font-bold transition inline-flex items-center gap-1.5"
            >
              <span>{t('fpo.approveGrade')}</span>
              <Check className="w-3.5 h-3.5" />
            </button>
          </>
        }
      >
        {selectedHarvestForVerify && (
          <div className="space-y-4 text-xs">
            <div className="p-3.5 bg-slate-50 rounded-2xl border border-slate-200 grid grid-cols-2 gap-2">
              <div>
                <span className="text-3xs uppercase font-bold text-slate-500">{t('fpo.colContributingFarmer')}</span>
                <p className="font-bold text-slate-900">{selectedHarvestForVerify.farmer_name}</p>
              </div>
              <div>
                <span className="text-3xs uppercase font-bold text-slate-500">{t('fpo.colFarmerPlot')}</span>
                <p className="font-bold text-slate-900">{selectedHarvestForVerify.farm_name}</p>
              </div>
              <div>
                <span className="text-3xs uppercase font-bold text-slate-500">{t('fpo.colCropVariety')}</span>
                <p className="font-bold text-slate-900">
                  {selectedHarvestForVerify.crop_name} ({selectedHarvestForVerify.variety || 'Standard'})
                </p>
              </div>
              <div>
                <span className="text-3xs uppercase font-bold text-slate-500">{t('fpo.colTotalQty')}</span>
                <p className="font-bold text-emerald-800">
                  {selectedHarvestForVerify.quantity} {selectedHarvestForVerify.measurement_unit}
                </p>
              </div>
            </div>

            <div>
              <label className="block text-3xs font-bold uppercase tracking-wider text-slate-700 mb-1.5">
                {t('fpo.assignGradeLabel')}
              </label>
              <select
                value={verificationGrade}
                onChange={(e) => setVerificationGrade(e.target.value)}
                className="w-full text-xs border border-slate-300 rounded-xl px-3.5 py-2.5 outline-none focus:ring-2 focus:ring-emerald-500 bg-white"
              >
                <option value="Grade A Premium">{t('status.Grade A Premium')}</option>
                <option value="Grade A Standard">{t('status.Grade A Standard')}</option>
                <option value="Grade B">{t('status.Grade B')}</option>
              </select>
            </div>

            <div>
              <label className="block text-3xs font-bold uppercase tracking-wider text-slate-700 mb-1.5">
                {t('fpo.remarksLabel')}
              </label>
              <textarea
                rows={3}
                value={verificationRemarks}
                onChange={(e) => setVerificationRemarks(e.target.value)}
                className="w-full text-xs border border-slate-300 rounded-xl p-3 outline-none focus:ring-2 focus:ring-emerald-500"
              />
            </div>
          </div>
        )}
      </Modal>

      {/* MODAL 2: LOGISTICS DISPATCH */}
      <Modal
        isOpen={!!selectedOrderForDispatch}
        onClose={() => setSelectedOrderForDispatch(null)}
        title={t('fpo.dispatchModalTitle', { id: selectedOrderForDispatch?.order_id || '' })}
        description={t('fpo.dispatchModalDesc')}
        footer={
          <>
            <button
              onClick={() => setSelectedOrderForDispatch(null)}
              className="px-4 py-2 rounded-xl border border-slate-300 text-slate-700 hover:bg-slate-50 text-xs font-bold transition"
            >
              {t('common.cancel')}
            </button>
            <button
              onClick={handleDispatchConsignment}
              className="px-5 py-2 rounded-xl bg-blue-700 hover:bg-blue-800 text-white text-xs font-bold transition"
            >
              {t('fpo.confirmDispatchBtn')}
            </button>
          </>
        }
      >
        {selectedOrderForDispatch && (
          <div className="space-y-4 text-xs">
            <div className="p-3 bg-blue-50/60 rounded-xl border border-blue-200">
              <p className="font-bold text-blue-900">{selectedOrderForDispatch.buyer_name || 'AgroCorp Ltd'}</p>
              <p className="text-3xs text-blue-700 mt-0.5">
                {selectedOrderForDispatch.batch_code} • {selectedOrderForDispatch.requested_quantity} {t('common.qtl')}
              </p>
            </div>

            <div>
              <label className="block text-3xs font-bold uppercase tracking-wider text-slate-700 mb-1.5">
                {t('fpo.carrierLabel')}
              </label>
              <input
                type="text"
                value={carrierName}
                onChange={(e) => setCarrierName(e.target.value)}
                className="w-full text-xs border border-slate-300 rounded-xl px-3.5 py-2.5 outline-none focus:ring-2 focus:ring-blue-500"
              />
            </div>

            <div>
              <label className="block text-3xs font-bold uppercase tracking-wider text-slate-700 mb-1.5">
                {t('fpo.vehicleLabel')}
              </label>
              <input
                type="text"
                value={vehicleNumber}
                onChange={(e) => setVehicleNumber(e.target.value)}
                className="w-full text-xs border border-slate-300 rounded-xl px-3.5 py-2.5 outline-none focus:ring-2 focus:ring-blue-500 font-mono"
              />
            </div>

            <div>
              <label className="block text-3xs font-bold uppercase tracking-wider text-slate-700 mb-1.5">
                {t('fpo.waybillLabel')}
              </label>
              <input
                type="text"
                value={waybillNumber}
                onChange={(e) => setWaybillNumber(e.target.value)}
                className="w-full text-xs border border-slate-300 rounded-xl px-3.5 py-2.5 outline-none focus:ring-2 focus:ring-blue-500 font-mono"
              />
            </div>

            <div>
              <label className="block text-3xs font-bold uppercase tracking-wider text-slate-700 mb-1.5">
                {t('fpo.dispatchNotesLabel')}
              </label>
              <input
                type="text"
                value={dispatchNotes}
                onChange={(e) => setDispatchNotes(e.target.value)}
                className="w-full text-xs border border-slate-300 rounded-xl px-3.5 py-2.5 outline-none focus:ring-2 focus:ring-blue-500"
              />
            </div>
          </div>
        )}
      </Modal>

      {/* MODAL 3: PAYMENT RECONCILIATION */}
      <Modal
        isOpen={!!selectedPaymentForReconcile}
        onClose={() => setSelectedPaymentForReconcile(null)}
        title={t('fpo.reconcileModalTitle', { id: selectedPaymentForReconcile?.payment_id || '' })}
        description={t('fpo.reconcileModalDesc')}
        footer={
          <>
            <button
              onClick={() => setSelectedPaymentForReconcile(null)}
              className="px-4 py-2 rounded-xl border border-slate-300 text-slate-700 hover:bg-slate-50 text-xs font-bold transition"
            >
              {t('common.cancel')}
            </button>
            <button
              onClick={handleReconcilePayment}
              className="px-5 py-2 rounded-xl bg-purple-700 hover:bg-purple-800 text-white text-xs font-bold transition inline-flex items-center gap-1.5"
            >
              <span>{t('fpo.reconcileConfirmBtn')}</span>
              <Check className="w-3.5 h-3.5" />
            </button>
          </>
        }
      >
        {selectedPaymentForReconcile && (
          <div className="space-y-4 text-xs">
            <div className="p-3 bg-purple-50/60 rounded-xl border border-purple-200">
              <p className="font-bold text-purple-900">{formatINR(selectedPaymentForReconcile.amount)}</p>
              <p className="text-3xs text-purple-700 mt-0.5">
                #{selectedPaymentForReconcile.order_id} • {selectedPaymentForReconcile.payment_method}
              </p>
            </div>

            <div>
              <label className="block text-3xs font-bold uppercase tracking-wider text-slate-700 mb-1.5">
                {t('fpo.utrLabel')}
              </label>
              <input
                type="text"
                value={bankStatementRef}
                onChange={(e) => setBankStatementRef(e.target.value)}
                placeholder="e.g. UTR-HDFC-99420188"
                className="w-full text-xs border border-slate-300 rounded-xl px-3.5 py-2.5 outline-none focus:ring-2 focus:ring-purple-500 font-mono"
              />
            </div>

            <div>
              <label className="block text-3xs font-bold uppercase tracking-wider text-slate-700 mb-1.5">
                {t('fpo.reconRemarksLabel')}
              </label>
              <textarea
                rows={2}
                value={reconciliationNotes}
                onChange={(e) => setReconciliationNotes(e.target.value)}
                className="w-full text-xs border border-slate-300 rounded-xl p-3 outline-none focus:ring-2 focus:ring-purple-500"
              />
            </div>
          </div>
        )}
      </Modal>

      {/* MODAL 4: QR CERTIFICATE & PRINT */}
      <QrCertificateModal
        batch={selectedBatchForQr}
        authToken={token}
        canManage={true}
        onClose={() => setSelectedBatchForQr(null)}
        onUpdated={async () => {
          if (token) await loadAllData(token);
        }}
        onNotify={(type, text) => setToast({ type, text })}
      />
    </div>
  );
}
