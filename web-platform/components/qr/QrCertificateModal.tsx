'use client';

import React, { useState, useEffect } from 'react';
import { Modal } from '@/components/ui/Modal';
import { Badge } from '@/components/ui/Badge';
import { formatDateTime } from '@/lib/utils';
import { useTranslation } from '@/lib/i18n';
import {
  QrCode,
  Download,
  Printer,
  RefreshCw,
  Copy,
  Check,
  ExternalLink,
  ShieldAlert,
  Ban,
  CheckCircle2,
  History,
} from 'lucide-react';

const API_BASE = process.env.NEXT_PUBLIC_API_URL || 'http://localhost:8001/api/v1';

export interface BatchQrInfo {
  id: number;
  batch_id: string;
  fpo_name?: string | null;
  crop_name: string;
  variety?: string | null;
  total_quantity: number;
  measurement_unit: string;
  quality_grade: string;
  public_trace_token: string;
  public_trace_url?: string | null;
  qr_code_id?: string | null;
  qr_status?: string | null;
  qr_scan_count?: number;
}

interface QrHistoryItem {
  qr_code_id: string;
  token: string;
  target_url: string;
  status: string;
  version: number;
  reason?: string | null;
  scan_count: number;
  revoked_at?: string | null;
  created_at: string;
}

interface QrCertificateModalProps {
  batch: BatchQrInfo | null;
  authToken?: string | null;
  canManage?: boolean;
  onClose: () => void;
  onUpdated?: () => Promise<void> | void;
  onNotify?: (type: 'success' | 'error' | 'warning' | 'info', text: string) => void;
}

export function QrCertificateModal({
  batch,
  authToken,
  canManage = false,
  onClose,
  onUpdated,
  onNotify,
}: QrCertificateModalProps) {
  const { t } = useTranslation();
  const [copiedUrl, setCopiedUrl] = useState(false);
  const [imageFormat, setImageFormat] = useState<'png' | 'svg'>('png');
  const [regenReason, setRegenReason] = useState('');
  const [showRegenForm, setShowRegenForm] = useState(false);
  const [busy, setBusy] = useState(false);
  const [history, setHistory] = useState<QrHistoryItem[]>([]);
  const [showHistory, setShowHistory] = useState(false);

  const activeToken = batch?.public_trace_token || '';
  const qrStatus = (batch?.qr_status || 'ACTIVE').toUpperCase();
  const isActive = qrStatus === 'ACTIVE';

  const traceUrl =
    batch?.public_trace_url ||
    (typeof window !== 'undefined' && activeToken
      ? `${window.location.origin}/trace/${activeToken}`
      : `/trace/${activeToken}`);

  const pngUrl = `${API_BASE}/trace/${activeToken}/qr-png`;
  const pngLabeledUrl = `${API_BASE}/trace/${activeToken}/qr-png?labeled=1`;
  const svgUrl = `${API_BASE}/trace/${activeToken}/qr-svg`;

  useEffect(() => {
    setShowRegenForm(false);
    setRegenReason('');
    setShowHistory(false);
    setHistory([]);
  }, [batch?.id, batch?.public_trace_token]);

  if (!batch) return null;

  async function copyUrl() {
    try {
      await navigator.clipboard.writeText(traceUrl);
      setCopiedUrl(true);
      setTimeout(() => setCopiedUrl(false), 2000);
    } catch {
      onNotify?.('error', 'Unable to copy URL to clipboard');
    }
  }

  function handlePrintLabel() {
    if (!batch || !isActive) return;
    const printWin = window.open('', '_blank', 'width=520,height=680');
    if (!printWin) {
      onNotify?.('warning', 'Please allow pop-ups to print the QR label.');
      return;
    }
    const safeTitle = `${batch.batch_id} - ${batch.crop_name}`;
    printWin.document.write(`<!DOCTYPE html>
<html>
<head>
  <meta charset="utf-8" />
  <title>Print QR Label — ${safeTitle}</title>
  <style>
    body { font-family: system-ui, -apple-system, sans-serif; margin: 24px; color: #0f172a; }
    .label-card { border: 2px solid #065f46; border-radius: 16px; max-width: 380px; margin: 0 auto; overflow: hidden; }
    .label-head { background: #064e3b; color: #fff; padding: 14px 18px; text-align: center; }
    .label-head h1 { font-size: 14px; margin: 0; letter-spacing: 0.08em; text-transform: uppercase; }
    .label-head p { font-size: 11px; margin: 4px 0 0; color: #a7f3d0; }
    .qr-wrap { padding: 18px; text-align: center; background: #fff; }
    .qr-wrap img { width: 240px; height: 240px; display: block; margin: 0 auto; }
    .meta { padding: 14px 18px; background: #f8fafc; border-top: 1px solid #e2e8f0; font-size: 12px; line-height: 1.55; }
    .meta strong { color: #064e3b; }
    .url { font-family: monospace; font-size: 10px; color: #475569; word-break: break-all; margin-top: 6px; }
    @media print { body { margin: 0; } .no-print { display: none; } }
  </style>
</head>
<body>
  <div class="label-card">
    <div class="label-head">
      <h1>Kisan Passport • Verified Produce</h1>
      <p>${batch.fpo_name || 'Verified FPO Collective'}</p>
    </div>
    <div class="qr-wrap">
      <img src="${svgUrl}" alt="QR Code ${batch.batch_id}" />
    </div>
    <div class="meta">
      <div><strong>Batch ID:</strong> ${batch.batch_id}</div>
      <div><strong>Produce:</strong> ${batch.crop_name}${batch.variety ? ` (${batch.variety})` : ''}</div>
      <div><strong>Quality Grade:</strong> ${batch.quality_grade} • <strong>Qty:</strong> ${batch.total_quantity} ${batch.measurement_unit}</div>
      <div style="margin-top:6px; font-weight:600; color:#065f46;">Scan with your phone camera to verify farm origin &amp; quality</div>
      <div class="url">${traceUrl}</div>
    </div>
  </div>
  <script>
    window.onload = function() { setTimeout(function() { window.print(); }, 250); };
  </script>
</body>
</html>`);
    printWin.document.close();
  }

  async function handleToggleStatus(targetStatus: 'ACTIVE' | 'DISABLED' | 'REVOKED') {
    if (!authToken || !batch) return;
    setBusy(true);
    try {
      const res = await fetch(`${API_BASE}/batches/${batch.id}/qr/status`, {
        method: 'PUT',
        headers: {
          'Content-Type': 'application/json',
          Authorization: `Bearer ${authToken}`,
        },
        body: JSON.stringify({
          status: targetStatus,
          reason: `QR marked ${targetStatus} via FPO management console`,
        }),
      });
      const data = await res.json();
      if (!res.ok) throw new Error(data.detail || 'Failed to update QR status');
      onNotify?.('success', `QR code ${data.qr_code_id} status updated to ${data.status}.`);
      await onUpdated?.();
    } catch (err: any) {
      onNotify?.('error', err.message || 'Failed to update QR status');
    } finally {
      setBusy(false);
    }
  }

  async function handleRegenerate() {
    if (!authToken || !batch) return;
    if (!regenReason.trim()) {
      onNotify?.('warning', 'Please enter a reason before regenerating the QR code.');
      return;
    }
    setBusy(true);
    try {
      const res = await fetch(`${API_BASE}/batches/${batch.id}/qr/regenerate`, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
          Authorization: `Bearer ${authToken}`,
        },
        body: JSON.stringify({ reason: regenReason.trim() }),
      });
      const data = await res.json();
      if (!res.ok) throw new Error(data.detail || 'QR regeneration failed');
      onNotify?.(
        'success',
        `New QR code ${data.qr_code_id} generated (v${data.version}). Previous QR token has been revoked.`
      );
      setShowRegenForm(false);
      setRegenReason('');
      await onUpdated?.();
    } catch (err: any) {
      onNotify?.('error', err.message || 'QR regeneration failed');
    } finally {
      setBusy(false);
    }
  }

  async function loadHistory() {
    if (!authToken || !batch) return;
    if (showHistory) {
      setShowHistory(false);
      return;
    }
    try {
      const res = await fetch(`${API_BASE}/batches/${batch.id}/qr/history`, {
        headers: { Authorization: `Bearer ${authToken}` },
      });
      if (res.ok) {
        setHistory(await res.json());
        setShowHistory(true);
      }
    } catch {
      onNotify?.('error', 'Failed to load QR version history');
    }
  }

  return (
    <Modal
      isOpen={!!batch}
      onClose={onClose}
      title={t('qr.modalTitle', { id: batch.batch_id })}
      description={`${batch.crop_name}${batch.variety ? ` (${batch.variety})` : ''} • ${batch.total_quantity} ${batch.measurement_unit} • ${batch.quality_grade}`}
      maxWidth="xl"
      footer={
        <>
          <a
            href={`/trace/${activeToken}`}
            target="_blank"
            rel="noopener noreferrer"
            className="px-4 py-2 rounded-xl border border-slate-300 text-slate-700 hover:bg-slate-50 text-xs font-bold transition inline-flex items-center gap-1.5"
          >
            <ExternalLink className="w-3.5 h-3.5" />
            <span>{t('qr.openPublicTrace')}</span>
          </a>
          <button
            type="button"
            onClick={onClose}
            className="px-5 py-2 rounded-xl bg-slate-900 hover:bg-slate-800 text-white text-xs font-bold transition"
          >
            {t('common.close')}
          </button>
        </>
      }
    >
      <div className="space-y-5 text-xs">
        {/* Status & Telemetry Row */}
        <div className="flex flex-wrap items-center justify-between gap-2 p-3 bg-slate-50 rounded-2xl border border-slate-200">
          <div className="flex items-center gap-2">
            <QrCode className="w-4 h-4 text-emerald-700" />
            <span className="font-mono font-bold text-slate-800">{batch.qr_code_id || 'QR Record'}</span>
            <Badge variant={isActive ? 'success' : 'danger'} dot>
              {t(`status.${qrStatus}`) !== `status.${qrStatus}` ? t(`status.${qrStatus}`) : qrStatus}
            </Badge>
          </div>
          <div className="text-3xs text-slate-500 font-mono">
            {t('qr.publicScans')} <strong className="text-slate-900">{batch.qr_scan_count ?? 0}</strong>
          </div>
        </div>

        {/* QR Image + Actions */}
        <div className="grid grid-cols-1 md:grid-cols-2 gap-5 items-center">
          <div className="flex flex-col items-center justify-center p-5 bg-white border-2 border-slate-200 rounded-2xl shadow-2xs">
            {isActive ? (
              <>
                <img
                  src={imageFormat === 'png' ? pngUrl : svgUrl}
                  alt={`QR Code for ${batch.batch_id}`}
                  className="w-52 h-52 object-contain"
                />
                <div className="mt-3 flex items-center gap-1 bg-slate-100 p-1 rounded-lg text-3xs font-bold">
                  <button
                    type="button"
                    onClick={() => setImageFormat('png')}
                    className={`px-2.5 py-1 rounded-md transition ${
                      imageFormat === 'png' ? 'bg-white text-slate-900 shadow-2xs' : 'text-slate-500'
                    }`}
                  >
                    {t('qr.pngPreview')}
                  </button>
                  <button
                    type="button"
                    onClick={() => setImageFormat('svg')}
                    className={`px-2.5 py-1 rounded-md transition ${
                      imageFormat === 'svg' ? 'bg-white text-slate-900 shadow-2xs' : 'text-slate-500'
                    }`}
                  >
                    {t('qr.vectorSvg')}
                  </button>
                </div>
              </>
            ) : (
              <div className="py-10 text-center space-y-2">
                <ShieldAlert className="w-10 h-10 text-rose-600 mx-auto" />
                <p className="font-bold text-rose-800">{qrStatus}</p>
              </div>
            )}
          </div>

          <div className="space-y-3">
            <div>
              <span className="text-3xs font-bold uppercase tracking-wider text-slate-500 block mb-1">
                {t('qr.encodedUrl')}
              </span>
              <div className="flex items-center gap-1.5 bg-slate-50 border border-slate-200 rounded-xl p-2">
                <span className="font-mono text-3xs text-slate-700 break-all flex-1">{traceUrl}</span>
                <button
                  type="button"
                  onClick={copyUrl}
                  className="px-2.5 py-1.5 rounded-lg bg-white border border-slate-300 hover:bg-slate-100 text-slate-700 font-bold text-3xs inline-flex items-center gap-1 shrink-0"
                >
                  {copiedUrl ? <Check className="w-3 h-3 text-emerald-600" /> : <Copy className="w-3 h-3" />}
                  <span>{copiedUrl ? t('common.copied') : t('common.copy')}</span>
                </button>
              </div>
            </div>

            {isActive && (
              <div className="grid grid-cols-1 gap-2 pt-1">
                <a
                  href={`${pngUrl}?download=1`}
                  download={`kisan-passport-${batch.batch_id}.png`}
                  className="w-full py-2.5 px-4 rounded-xl bg-emerald-700 hover:bg-emerald-800 text-white font-bold text-xs flex items-center justify-center gap-2 transition"
                >
                  <Download className="w-3.5 h-3.5" />
                  <span>{t('qr.downloadPng')}</span>
                </a>

                <a
                  href={`${pngLabeledUrl}&download=1`}
                  download={`kisan-passport-${batch.batch_id}-label.png`}
                  className="w-full py-2.5 px-4 rounded-xl bg-emerald-50 hover:bg-emerald-100 text-emerald-900 border border-emerald-200 font-bold text-xs flex items-center justify-center gap-2 transition"
                >
                  <Download className="w-3.5 h-3.5" />
                  <span>{t('qr.downloadSticker')}</span>
                </a>

                <a
                  href={`${svgUrl}?download=1`}
                  download={`kisan-passport-${batch.batch_id}.svg`}
                  className="w-full py-2.5 px-4 rounded-xl bg-slate-50 hover:bg-slate-100 text-slate-800 border border-slate-200 font-bold text-xs flex items-center justify-center gap-2 transition"
                >
                  <Download className="w-3.5 h-3.5" />
                  <span>{t('qr.downloadSvg')}</span>
                </a>

                <button
                  type="button"
                  onClick={handlePrintLabel}
                  className="w-full py-2.5 px-4 rounded-xl bg-slate-900 hover:bg-slate-800 text-white font-bold text-xs flex items-center justify-center gap-2 transition"
                >
                  <Printer className="w-3.5 h-3.5" />
                  <span>{t('qr.printPacketLabel')}</span>
                </button>
              </div>
            )}
          </div>
        </div>

        {/* Controlled Lifecycle Actions for FPO / Admin */}
        {canManage && authToken && (
          <div className="pt-4 border-t border-slate-200 space-y-3">
            <div className="flex flex-wrap items-center justify-between gap-2">
              <span className="text-3xs font-bold uppercase tracking-wider text-slate-500">
                {t('qr.lifecycleTitle')}
              </span>
              <div className="flex flex-wrap items-center gap-2">
                {qrStatus === 'ACTIVE' && (
                  <button
                    type="button"
                    disabled={busy}
                    onClick={() => handleToggleStatus('DISABLED')}
                    className="px-3 py-1.5 rounded-lg border border-amber-300 bg-amber-50 hover:bg-amber-100 text-amber-900 font-bold text-3xs inline-flex items-center gap-1 transition"
                  >
                    <Ban className="w-3 h-3" />
                    <span>{t('qr.disableQr')}</span>
                  </button>
                )}
                {qrStatus === 'DISABLED' && (
                  <button
                    type="button"
                    disabled={busy}
                    onClick={() => handleToggleStatus('ACTIVE')}
                    className="px-3 py-1.5 rounded-lg border border-emerald-300 bg-emerald-50 hover:bg-emerald-100 text-emerald-900 font-bold text-3xs inline-flex items-center gap-1 transition"
                  >
                    <CheckCircle2 className="w-3 h-3" />
                    <span>{t('qr.reEnableQr')}</span>
                  </button>
                )}
                <button
                  type="button"
                  disabled={busy}
                  onClick={() => setShowRegenForm((v) => !v)}
                  className="px-3 py-1.5 rounded-lg border border-slate-300 bg-white hover:bg-slate-50 text-slate-800 font-bold text-3xs inline-flex items-center gap-1 transition"
                >
                  <RefreshCw className="w-3 h-3" />
                  <span>{t('qr.regenerateQr')}</span>
                </button>
                <button
                  type="button"
                  onClick={loadHistory}
                  className="px-3 py-1.5 rounded-lg border border-slate-200 bg-slate-50 hover:bg-slate-100 text-slate-700 font-bold text-3xs inline-flex items-center gap-1 transition"
                >
                  <History className="w-3 h-3" />
                  <span>{showHistory ? t('qr.hideHistory') : t('qr.qrHistory')}</span>
                </button>
              </div>
            </div>

            {showRegenForm && (
              <div className="p-3.5 bg-amber-50 border border-amber-200 rounded-2xl space-y-2.5">
                <p className="text-3xs text-amber-900 font-semibold">
                  {t('qr.regenWarning', { token: activeToken })}
                </p>
                <div className="flex flex-col sm:flex-row gap-2">
                  <input
                    type="text"
                    value={regenReason}
                    onChange={(e) => setRegenReason(e.target.value)}
                    placeholder={t('qr.regenPlaceholder')}
                    className="flex-1 text-xs border border-amber-300 rounded-xl px-3 py-2 bg-white outline-none focus:ring-2 focus:ring-amber-500"
                  />
                  <button
                    type="button"
                    disabled={busy}
                    onClick={handleRegenerate}
                    className="px-4 py-2 rounded-xl bg-amber-700 hover:bg-amber-800 text-white font-bold text-xs transition shrink-0"
                  >
                    {busy ? t('qr.regenerating') : t('qr.confirmRegen')}
                  </button>
                </div>
              </div>
            )}

            {showHistory && history.length > 0 && (
              <div className="border border-slate-200 rounded-xl overflow-hidden">
                <div className="bg-slate-50 px-3 py-2 text-3xs font-bold uppercase text-slate-500 border-b border-slate-200">
                  {t('qr.auditHistoryTitle')}
                </div>
                <div className="divide-y divide-slate-100 max-h-40 overflow-y-auto">
                  {history.map((h) => (
                    <div key={h.qr_code_id} className="p-2.5 flex items-center justify-between gap-2 text-3xs">
                      <div>
                        <span className="font-mono font-bold text-slate-800">
                          v{h.version} • {h.qr_code_id}
                        </span>
                        <span className="text-slate-500 block">
                          {h.reason || 'Generated'} • {formatDateTime(h.created_at)}
                        </span>
                      </div>
                      <div className="text-right">
                        <Badge variant={h.status === 'ACTIVE' ? 'success' : 'danger'}>{h.status}</Badge>
                        <span className="block text-slate-400 font-mono mt-0.5">{h.scan_count}</span>
                      </div>
                    </div>
                  ))}
                </div>
              </div>
            )}
          </div>
        )}
      </div>
    </Modal>
  );
}
