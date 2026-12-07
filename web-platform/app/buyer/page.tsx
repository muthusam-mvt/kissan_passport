'use client';

import React, { useState, useEffect } from 'react';
import { Navbar } from '@/components/ui/Navbar';
import { StatCard } from '@/components/ui/StatCard';
import { StatusBadge } from '@/components/ui/Badge';
import { Modal } from '@/components/ui/Modal';
import { Toast, ToastMessage } from '@/components/ui/Toast';
import { AuthCard } from '@/components/ui/AuthCard';
import { QrCertificateModal } from '@/components/qr/QrCertificateModal';
import { formatINR } from '@/lib/utils';
import { useTranslation } from '@/lib/i18n';
import {
  CheckCircle2,
  Package,
  QrCode,
  ArrowRight,
  Check,
} from 'lucide-react';

const API_BASE = process.env.NEXT_PUBLIC_API_URL || 'http://localhost:8001/api/v1';

interface Batch {
  id: number;
  batch_id: string;
  fpo_name: string;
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
  contributing_farmers_count: number;
}

interface PurchaseOrder {
  id: number;
  order_id: string;
  batch_id: number;
  batch_code: string;
  public_trace_token?: string | null;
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
  acceptance_remarks?: string | null;
  order_date: string;
}

export default function BuyerPortal() {
  const { t } = useTranslation();
  const [token, setToken] = useState<string | null>(null);
  const [currentUser, setCurrentUser] = useState<{ full_name: string; role: string } | null>(null);
  const [batches, setBatches] = useState<Batch[]>([]);
  const [orders, setOrders] = useState<PurchaseOrder[]>([]);
  const [activeTab, setActiveTab] = useState<'available' | 'orders'>('available');

  const [authError, setAuthError] = useState<string | null>(null);
  const [loading, setLoading] = useState(false);
  const [toast, setToast] = useState<ToastMessage | null>(null);

  const [selectedBatchForOrder, setSelectedBatchForOrder] = useState<Batch | null>(null);
  const [orderQuantity, setOrderQuantity] = useState(100);
  const [orderPrice, setOrderPrice] = useState(4850);
  const [destinationAddress, setDestinationAddress] = useState(
    'AgroCorp Soya Processing Plant #3, MIDC Kurkumbh, Pune, Maharashtra'
  );

  const [selectedOrderForAccept, setSelectedOrderForAccept] = useState<PurchaseOrder | null>(null);
  const [acceptanceRemarks, setAcceptanceRemarks] = useState(
    'Quality inspection passed. Consignment accepted into silo.'
  );
  const [selectedBatchForQr, setSelectedBatchForQr] = useState<Batch | null>(null);

  useEffect(() => {
    const savedToken = typeof window !== 'undefined' ? localStorage.getItem('kp_buyer_token') || localStorage.getItem('kp_token') : null;
    const savedRole = typeof window !== 'undefined' ? localStorage.getItem('kp_role') : null;
    if (savedToken && (savedRole === 'BUYER' || savedRole === 'ADMIN')) {
      setToken(savedToken);
      setCurrentUser({
        full_name: localStorage.getItem('kp_user_name') || 'Vikram Mehta (AgroCorp Ltd)',
        role: savedRole,
      });
      loadBuyerData(savedToken);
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
        if (data.role !== 'BUYER' && data.role !== 'ADMIN') {
          setAuthError(t('auth.accessDeniedBuyer'));
          return;
        }
        setToken(data.access_token);
        setCurrentUser({ full_name: data.full_name || 'Vikram Mehta', role: data.role });
        localStorage.setItem('kp_token', data.access_token);
        localStorage.setItem('kp_buyer_token', data.access_token);
        localStorage.setItem('kp_role', data.role);
        localStorage.setItem('kp_user_name', data.full_name || 'Vikram Mehta (AgroCorp Ltd)');
        await loadBuyerData(data.access_token);
        setToast({ type: 'success', text: t('buyer.loginSuccess') });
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
    localStorage.removeItem('kp_buyer_token');
    localStorage.removeItem('kp_role');
    localStorage.removeItem('kp_user_name');
    setToken(null);
    setCurrentUser(null);
    setBatches([]);
    setOrders([]);
  }

  async function loadBuyerData(authToken: string) {
    setLoading(true);
    try {
      const headers = { Authorization: `Bearer ${authToken}` };
      const [batchesRes, ordersRes] = await Promise.all([
        fetch(`${API_BASE}/batches/`, { headers }).then((r) => (r.ok ? r.json() : [])),
        fetch(`${API_BASE}/orders/`, { headers }).then((r) => (r.ok ? r.json() : [])),
      ]);

      if (Array.isArray(batchesRes)) setBatches(batchesRes);
      if (Array.isArray(ordersRes)) setOrders(ordersRes);
    } catch (e: any) {
      setToast({ type: 'error', text: e.message || 'Error loading buyer procurement data' });
    } finally {
      setLoading(false);
    }
  }

  async function handleSubmitOrder() {
    if (!selectedBatchForOrder || !token) return;
    try {
      const res = await fetch(`${API_BASE}/orders/`, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
          Authorization: `Bearer ${token}`,
        },
        body: JSON.stringify({
          batch_id: selectedBatchForOrder.id,
          requested_quantity: orderQuantity,
          agreed_price_per_unit: orderPrice,
          destination_address: destinationAddress,
        }),
      });
      const data = await res.json();
      if (res.ok) {
        setToast({
          type: 'success',
          text: t('buyer.msgPoCreated', { id: data.order_id, fpo: selectedBatchForOrder.fpo_name || 'FPO' }),
        });
        setSelectedBatchForOrder(null);
        setActiveTab('orders');
        await loadBuyerData(token);
      } else {
        setToast({ type: 'error', text: data.detail || 'Failed to create order' });
      }
    } catch (e: any) {
      setToast({ type: 'error', text: e.message });
    }
  }

  async function handleConfirmAcceptance() {
    if (!selectedOrderForAccept || !token) return;
    try {
      const res = await fetch(`${API_BASE}/orders/${selectedOrderForAccept.id}/accept`, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
          Authorization: `Bearer ${token}`,
        },
        body: JSON.stringify({
          acceptance_remarks: acceptanceRemarks || 'Quality inspection passed. Consignment accepted into silo.',
        }),
      });
      if (res.ok) {
        setToast({
          type: 'success',
          text: t('buyer.msgOrderAccepted', { id: selectedOrderForAccept.order_id }),
        });
        setSelectedOrderForAccept(null);
        await loadBuyerData(token);
      } else {
        const data = await res.json();
        setToast({ type: 'error', text: data.detail || 'Failed to accept order' });
      }
    } catch (e: any) {
      setToast({ type: 'error', text: e.message });
    }
  }

  const activeDeliveries = orders.filter((o) => o.delivery_status === 'DISPATCHED');
  const acceptedOrders = orders.filter((o) => o.delivery_status === 'ACCEPTED');
  const totalProcuredAmount = orders.reduce((sum, o) => sum + (o.total_amount || 0), 0);

  if (!token) {
    return (
      <AuthCard
        title={t('buyer.loginTitle')}
        subtitle={t('buyer.loginSubtitle')}
        roleBadgeText={t('buyer.roleBadge')}
        roleIconText="BP"
        accent="blue"
        demoCredentials={{ phone: '9876543220', pass: 'Password@123', label: t('buyer.demoLabel') }}
        onSubmit={handleLogin}
        error={authError}
        loading={loading}
      />
    );
  }

  return (
    <div className="min-h-screen bg-slate-50 flex flex-col">
      <Navbar
        portalName={t('buyer.portalName')}
        portalSubtitle={t('buyer.portalSubtitle')}
        portalBadge="BP"
        userFullName={currentUser?.full_name}
        userRole={t('buyer.roleLabel')}
        onLogout={handleLogout}
        headerColorClass="bg-blue-900"
      />

      <div className="bg-white border-b border-slate-200">
        <div className="max-w-7xl mx-auto px-6 flex items-center justify-between">
          <div className="flex space-x-8 overflow-x-auto no-scrollbar">
            <button
              onClick={() => {
                setActiveTab('available');
                setToast(null);
              }}
              className={`py-4 text-sm font-semibold border-b-2 transition ${
                activeTab === 'available'
                  ? 'border-blue-600 text-blue-800'
                  : 'border-transparent text-slate-500 hover:text-slate-800'
              }`}
            >
              {t('buyer.tabAvailable', { count: batches.length })}
            </button>

            <button
              onClick={() => {
                setActiveTab('orders');
                setToast(null);
              }}
              className={`py-4 text-sm font-semibold border-b-2 transition flex items-center gap-2 ${
                activeTab === 'orders'
                  ? 'border-blue-600 text-blue-800'
                  : 'border-transparent text-slate-500 hover:text-slate-800'
              }`}
            >
              <span>{t('buyer.tabOrders', { count: orders.length })}</span>
              {activeDeliveries.length > 0 && (
                <span className="bg-amber-100 text-amber-800 text-xs px-2 py-0.5 rounded-full font-bold">
                  {t('buyer.inTransitBadge', { count: activeDeliveries.length })}
                </span>
              )}
            </button>
          </div>

          <button
            onClick={() => token && loadBuyerData(token)}
            disabled={loading}
            className="hidden sm:inline-flex items-center text-xs text-slate-600 hover:text-slate-900 border border-slate-200 px-3 py-1.5 rounded-lg hover:bg-slate-50 transition font-medium"
          >
            {loading ? t('common.refreshing') : t('common.refresh')}
          </button>
        </div>
      </div>

      <main className="max-w-7xl mx-auto px-6 py-8 flex-1 w-full space-y-6">
        <Toast message={toast} onClose={() => setToast(null)} />

        <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-4">
          <StatCard
            label={t('buyer.kpiStock')}
            value={`${batches.length}`}
            subtext={t('buyer.kpiStockSub')}
            accent="blue"
          />
          <StatCard
            label={t('buyer.kpiTransit')}
            value={activeDeliveries.length}
            subtext={t('buyer.kpiTransitSub')}
            accent={activeDeliveries.length > 0 ? 'amber' : 'slate'}
          />
          <StatCard
            label={t('buyer.kpiAccepted')}
            value={acceptedOrders.length}
            subtext={t('buyer.kpiAcceptedSub')}
            accent="emerald"
            badge={t('status.ACCEPTED')}
          />
          <StatCard
            label={t('buyer.kpiVolume')}
            value={formatINR(totalProcuredAmount)}
            subtext={t('buyer.kpiVolumeSub', { count: orders.length })}
            accent="purple"
          />
        </div>

        {/* TAB 1: AVAILABLE BATCHES */}
        {activeTab === 'available' && (
          <div className="space-y-6 animate-in fade-in duration-150">
            <div className="flex justify-between items-center">
              <div>
                <h3 className="font-extrabold text-base sm:text-lg text-slate-900">{t('buyer.availTitle')}</h3>
                <p className="text-xs text-slate-500 mt-0.5">{t('buyer.availDesc')}</p>
              </div>
            </div>

            {batches.length === 0 ? (
              <div className="bg-white rounded-3xl border border-slate-200 p-12 text-center text-sm text-slate-500 shadow-xs">
                <div className="w-12 h-12 rounded-2xl bg-slate-100 text-slate-600 flex items-center justify-center mx-auto mb-3">
                  <Package className="w-6 h-6" />
                </div>
                <p className="font-bold text-slate-800">{t('buyer.noBatchesTitle')}</p>
                <p className="text-xs text-slate-400 mt-1">{t('buyer.noBatchesDesc')}</p>
              </div>
            ) : (
              <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
                {batches.map((b) => (
                  <div
                    key={b.id}
                    className="bg-white rounded-3xl border border-slate-200 p-6 shadow-xs hover:shadow-md hover:border-blue-400 transition flex flex-col justify-between"
                  >
                    <div>
                      <div className="flex justify-between items-start gap-2 mb-3">
                        <div>
                          <span className="font-mono text-xs font-extrabold text-blue-800">{b.batch_id}</span>
                          <span className="text-3xs text-slate-400 block font-sans">
                            {b.fpo_name || 'Sahyadri FPO'}
                          </span>
                        </div>
                        <StatusBadge status={b.quality_grade} />
                      </div>

                      <h4 className="text-lg font-extrabold text-slate-900 mt-1">
                        {b.crop_name} <span className="text-xs text-slate-500 font-semibold">({b.variety})</span>
                      </h4>

                      <div className="my-4 p-3.5 bg-slate-50 rounded-2xl border border-slate-100 space-y-1.5 text-xs">
                        <div className="flex justify-between">
                          <span className="text-slate-500">{t('buyer.availableVolume')}</span>
                          <strong className="text-slate-900 font-extrabold">
                            {b.total_quantity} {b.measurement_unit}
                          </strong>
                        </div>
                        <div className="flex justify-between">
                          <span className="text-slate-500">{t('buyer.contributingFarms')}</span>
                          <strong className="text-slate-900">
                            {t('buyer.smallholders', { count: b.contributing_farmers_count || 1 })}
                          </strong>
                        </div>
                        <div className="flex justify-between">
                          <span className="text-slate-500">{t('buyer.originFpo')}</span>
                          <strong className="text-slate-900 truncate max-w-[160px]">{b.fpo_name || 'Verified FPO'}</strong>
                        </div>
                      </div>
                    </div>

                    <div className="pt-2 space-y-2">
                      <button
                        onClick={() => {
                          setSelectedBatchForOrder(b);
                          setOrderQuantity(Math.min(100, b.total_quantity));
                        }}
                        className="w-full py-2.5 rounded-xl bg-blue-700 hover:bg-blue-800 text-white font-bold text-xs transition shadow-2xs flex items-center justify-center gap-1.5"
                      >
                        <span>{t('buyer.createPoBtn')}</span>
                        <ArrowRight className="w-3.5 h-3.5" />
                      </button>

                      <div className="grid grid-cols-2 gap-2">
                        <button
                          type="button"
                          onClick={() => setSelectedBatchForQr(b)}
                          className="w-full py-2 rounded-xl bg-slate-50 hover:bg-slate-100 text-slate-700 border border-slate-200 font-bold text-3xs flex items-center justify-center gap-1.5 transition"
                        >
                          <QrCode className="w-3.5 h-3.5" />
                          <span>{t('buyer.viewQrBtn')}</span>
                        </button>
                        <a
                          href={`/trace/${b.public_trace_token}`}
                          target="_blank"
                          rel="noopener noreferrer"
                          className="w-full py-2 rounded-xl bg-emerald-50 hover:bg-emerald-100 text-emerald-800 border border-emerald-200 font-bold text-3xs flex items-center justify-center gap-1.5 transition"
                        >
                          <span>{t('buyer.originTraceBtn')}</span>
                        </a>
                      </div>
                    </div>
                  </div>
                ))}
              </div>
            )}
          </div>
        )}

        {/* TAB 2: MY ORDERS */}
        {activeTab === 'orders' && (
          <div className="bg-white rounded-3xl border border-slate-200 shadow-xs overflow-hidden animate-in fade-in duration-150">
            <div className="p-5 sm:p-6 border-b border-slate-100 flex justify-between items-center bg-slate-50/50">
              <div>
                <h3 className="font-extrabold text-base sm:text-lg text-slate-900">{t('buyer.ordersTitle')}</h3>
                <p className="text-xs text-slate-500 mt-0.5">{t('buyer.ordersDesc')}</p>
              </div>
              <span className="text-xs font-bold bg-slate-100 px-3 py-1 rounded-full text-slate-600">
                {t('buyer.totalContracts', { count: orders.length })}
              </span>
            </div>

            <div className="overflow-x-auto">
              <table className="w-full text-left text-sm text-slate-600">
                <thead className="bg-slate-50 text-3xs font-bold uppercase tracking-wider text-slate-500 border-b border-slate-100">
                  <tr>
                    <th className="px-6 py-3.5">{t('buyer.colPo')}</th>
                    <th className="px-6 py-3.5">{t('buyer.colBatch')}</th>
                    <th className="px-6 py-3.5">{t('buyer.colProduce')}</th>
                    <th className="px-6 py-3.5">{t('buyer.colQty')}</th>
                    <th className="px-6 py-3.5">{t('buyer.colAmt')}</th>
                    <th className="px-6 py-3.5">{t('buyer.colStatusTransporter')}</th>
                    <th className="px-6 py-3.5 text-right">{t('buyer.colAccept')}</th>
                  </tr>
                </thead>
                <tbody className="divide-y divide-slate-100 text-xs">
                  {orders.map((o) => (
                    <tr key={o.id} className="hover:bg-slate-50/80 transition-colors">
                      <td className="px-6 py-4 font-mono font-bold text-blue-800">{o.order_id}</td>
                      <td className="px-6 py-4 font-mono text-emerald-800">
                        <div>{o.batch_code}</div>
                        {o.public_trace_token && (
                          <a
                            href={`/trace/${o.public_trace_token}`}
                            target="_blank"
                            rel="noopener noreferrer"
                            className="inline-flex items-center gap-1 text-3xs font-sans font-bold text-blue-700 hover:underline mt-0.5"
                          >
                            <QrCode className="w-3 h-3" />
                            <span>{t('buyer.originTraceBtn')}</span>
                          </a>
                        )}
                      </td>
                      <td className="px-6 py-4 font-semibold text-slate-900">{o.crop_name}</td>
                      <td className="px-6 py-4">
                        <span className="font-extrabold text-slate-900">{o.requested_quantity} {t('common.qtl')}</span>
                        <span className="text-3xs text-slate-400 block font-sans">@ ₹{o.agreed_price_per_unit}</span>
                      </td>
                      <td className="px-6 py-4 font-extrabold text-slate-900">{formatINR(o.total_amount)}</td>
                      <td className="px-6 py-4">
                        <StatusBadge status={o.delivery_status} />
                        {o.carrier_name && (
                          <p className="text-3xs font-mono text-slate-500 mt-1">
                            {o.carrier_name} • {o.vehicle_number}
                          </p>
                        )}
                        {o.waybill_number && (
                          <p className="text-3xs font-mono font-bold text-blue-700">WB: {o.waybill_number}</p>
                        )}
                      </td>
                      <td className="px-6 py-4 text-right">
                        {o.delivery_status === 'DISPATCHED' ? (
                          <button
                            onClick={() => setSelectedOrderForAccept(o)}
                            className="px-3.5 py-1.5 rounded-xl bg-emerald-700 hover:bg-emerald-800 text-white font-bold text-3xs transition shadow-2xs inline-flex items-center gap-1"
                          >
                            <span>{t('buyer.acceptDeliveryBtn')}</span>
                            <Check className="w-3 h-3" />
                          </button>
                        ) : o.delivery_status === 'ACCEPTED' ? (
                          <span className="text-3xs font-bold text-emerald-700 bg-emerald-50 px-2.5 py-1 rounded-full border border-emerald-200 inline-flex items-center gap-1">
                            <CheckCircle2 className="w-3 h-3 text-emerald-600" />
                            <span>{t('buyer.siloVerified')}</span>
                          </span>
                        ) : (
                          <span className="text-3xs text-slate-400 italic">{t('buyer.awaitingDispatch')}</span>
                        )}
                      </td>
                    </tr>
                  ))}
                  {orders.length === 0 && (
                    <tr>
                      <td colSpan={7} className="text-center py-12 text-slate-400">{t('buyer.noOrders')}</td>
                    </tr>
                  )}
                </tbody>
              </table>
            </div>
          </div>
        )}
      </main>

      {/* MODAL 1: CREATE PO */}
      <Modal
        isOpen={!!selectedBatchForOrder}
        onClose={() => setSelectedBatchForOrder(null)}
        title={t('buyer.poModalTitle', { id: selectedBatchForOrder?.batch_id || '' })}
        description={t('buyer.poModalDesc')}
        footer={
          <>
            <button
              onClick={() => setSelectedBatchForOrder(null)}
              className="px-4 py-2 rounded-xl border border-slate-300 text-slate-700 hover:bg-slate-50 text-xs font-bold transition"
            >
              {t('common.cancel')}
            </button>
            <button
              onClick={handleSubmitOrder}
              className="px-5 py-2 rounded-xl bg-blue-700 hover:bg-blue-800 text-white text-xs font-bold transition"
            >
              {t('buyer.confirmPoBtn', { amount: formatINR(orderQuantity * orderPrice) })}
            </button>
          </>
        }
      >
        {selectedBatchForOrder && (
          <div className="space-y-4 text-xs">
            <div className="p-3.5 bg-blue-50/60 rounded-2xl border border-blue-200 grid grid-cols-2 gap-2">
              <div>
                <span className="text-3xs uppercase font-bold text-blue-700">{t('buyer.colProduce')}</span>
                <p className="font-bold text-slate-900">
                  {selectedBatchForOrder.crop_name} ({selectedBatchForOrder.variety})
                </p>
              </div>
              <div>
                <span className="text-3xs uppercase font-bold text-blue-700">{t('fpo.colGrade')}</span>
                <p className="font-bold text-slate-900">{selectedBatchForOrder.quality_grade}</p>
              </div>
              <div>
                <span className="text-3xs uppercase font-bold text-blue-700">{t('buyer.originFpo')}</span>
                <p className="font-bold text-slate-900">{selectedBatchForOrder.fpo_name || 'Sahyadri FPO'}</p>
              </div>
              <div>
                <span className="text-3xs uppercase font-bold text-blue-700">{t('buyer.availableVolume')}</span>
                <p className="font-bold text-emerald-800">
                  {selectedBatchForOrder.total_quantity} {selectedBatchForOrder.measurement_unit}
                </p>
              </div>
            </div>

            <div className="grid grid-cols-2 gap-4">
              <div>
                <label className="block text-3xs font-bold uppercase tracking-wider text-slate-700 mb-1.5">
                  {t('buyer.reqQtyLabel')}
                </label>
                <input
                  type="number"
                  min={1}
                  max={selectedBatchForOrder.total_quantity}
                  value={orderQuantity}
                  onChange={(e) => setOrderQuantity(parseFloat(e.target.value) || 0)}
                  className="w-full text-xs border border-slate-300 rounded-xl px-3.5 py-2.5 outline-none focus:ring-2 focus:ring-blue-500 font-bold"
                />
              </div>

              <div>
                <label className="block text-3xs font-bold uppercase tracking-wider text-slate-700 mb-1.5">
                  {t('buyer.agreedRateLabel')}
                </label>
                <input
                  type="number"
                  min={1000}
                  step={50}
                  value={orderPrice}
                  onChange={(e) => setOrderPrice(parseFloat(e.target.value) || 0)}
                  className="w-full text-xs border border-slate-300 rounded-xl px-3.5 py-2.5 outline-none focus:ring-2 focus:ring-blue-500 font-bold"
                />
              </div>
            </div>

            <div>
              <label className="block text-3xs font-bold uppercase tracking-wider text-slate-700 mb-1.5">
                {t('buyer.destAddressLabel')}
              </label>
              <textarea
                rows={2}
                value={destinationAddress}
                onChange={(e) => setDestinationAddress(e.target.value)}
                className="w-full text-xs border border-slate-300 rounded-xl p-3 outline-none focus:ring-2 focus:ring-blue-500"
              />
            </div>

            <div className="p-3 bg-slate-50 rounded-xl border border-slate-200 flex justify-between items-center text-xs">
              <span className="font-semibold text-slate-600">{t('buyer.estOrderVal')}</span>
              <span className="font-extrabold text-blue-900 text-sm">{formatINR(orderQuantity * orderPrice)}</span>
            </div>
          </div>
        )}
      </Modal>

      {/* MODAL 2: DELIVERY ACCEPTANCE */}
      <Modal
        isOpen={!!selectedOrderForAccept}
        onClose={() => setSelectedOrderForAccept(null)}
        title={t('buyer.acceptModalTitle', { id: selectedOrderForAccept?.order_id || '' })}
        description={t('buyer.acceptModalDesc')}
        footer={
          <>
            <button
              onClick={() => setSelectedOrderForAccept(null)}
              className="px-4 py-2 rounded-xl border border-slate-300 text-slate-700 hover:bg-slate-50 text-xs font-bold transition"
            >
              {t('common.cancel')}
            </button>
            <button
              onClick={handleConfirmAcceptance}
              className="px-5 py-2 rounded-xl bg-emerald-700 hover:bg-emerald-800 text-white text-xs font-bold transition inline-flex items-center gap-1.5"
            >
              <span>{t('buyer.verifyAcceptBtn')}</span>
              <Check className="w-3.5 h-3.5" />
            </button>
          </>
        }
      >
        {selectedOrderForAccept && (
          <div className="space-y-4 text-xs">
            <div className="p-3.5 bg-emerald-50/60 rounded-2xl border border-emerald-200">
              <p className="font-bold text-emerald-950">
                {selectedOrderForAccept.requested_quantity} {t('common.quintals')} • {selectedOrderForAccept.crop_name}
              </p>
              <p className="text-3xs text-emerald-800 mt-0.5">
                {selectedOrderForAccept.carrier_name || 'Kisan Logistics'} •{' '}
                {selectedOrderForAccept.vehicle_number || 'MH-12-Q-4521'} • WB:{' '}
                {selectedOrderForAccept.waybill_number}
              </p>
            </div>

            <div>
              <label className="block text-3xs font-bold uppercase tracking-wider text-slate-700 mb-1.5">
                {t('buyer.labRemarksLabel')}
              </label>
              <textarea
                rows={3}
                value={acceptanceRemarks}
                onChange={(e) => setAcceptanceRemarks(e.target.value)}
                className="w-full text-xs border border-slate-300 rounded-xl p-3 outline-none focus:ring-2 focus:ring-emerald-500"
              />
            </div>
          </div>
        )}
      </Modal>

      <QrCertificateModal
        batch={selectedBatchForQr}
        canManage={false}
        onClose={() => setSelectedBatchForQr(null)}
        onNotify={(type, text) => setToast({ type, text })}
      />
    </div>
  );
}
