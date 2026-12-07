'use client';

import React, { useEffect, useState } from 'react';
import { useParams } from 'next/navigation';
import Link from 'next/link';
import { Navbar } from '@/components/ui/Navbar';
import { Badge, StatusBadge } from '@/components/ui/Badge';
import { formatDateTime } from '@/lib/utils';
import { useTranslation } from '@/lib/i18n';
import {
  ShieldCheck,
  ShieldAlert,
  Check,
  Copy,
  User,
  MapPin,
  X,
  QrCode,
  Download,
  Printer,
  AlertTriangle,
} from 'lucide-react';

const API_BASE = process.env.NEXT_PUBLIC_API_URL || 'http://localhost:8001/api/v1';

interface OriginFarmer {
  farmer_display_name: string;
  village?: string | null;
  district: string;
  state: string;
  crop: string;
  variety?: string | null;
  harvest_date?: string | null;
  harvest_month_year: string;
  quality_grade?: string | null;
  is_verified: boolean;
  consent_status: string;
}

interface TimelineEvent {
  stage: string;
  title: string;
  description: string;
  timestamp: string;
  location: string;
  verified?: boolean;
}

interface TraceResponse {
  batch_id: string;
  public_token: string;
  public_trace_url?: string | null;
  crop_name: string;
  variety: string | null;
  product_category: string;
  quality_grade?: string | null;
  verification_status: string;
  is_verified: boolean;
  verification_remarks?: string | null;
  total_quantity: number;
  measurement_unit: string;
  fpo_name: string;
  fpo_code?: string | null;
  origin_region: string;
  harvest_period: string;
  harvest_dates?: string[];
  created_at: string;
  updated_at?: string | null;
  status: string;
  contributing_farms_count: number;
  cryptographic_hash?: string | null;
  hash_algorithm?: string;
  is_hash_verified: boolean;
  qr_code_id?: string | null;
  qr_status: string;
  qr_issued_at?: string | null;
  scan_count: number;
  origins: OriginFarmer[];
  timeline: TimelineEvent[];
  verification_badge: string;
  is_traceable: boolean;
}

interface TraceErrorInfo {
  title: string;
  message: string;
  errorCode?: string;
  qrStatus?: string;
  batchId?: string;
  revokedAt?: string | null;
  revokedReason?: string | null;
  activeTokenReplaced?: boolean;
}

export default function TracePage() {
  const { t } = useTranslation();
  const params = useParams();
  const token = (params?.token as string) || 'soya-baramati-2026-demo';
  const [data, setData] = useState<TraceResponse | null>(null);
  const [loading, setLoading] = useState(true);
  const [errorInfo, setErrorInfo] = useState<TraceErrorInfo | null>(null);
  const [copiedHash, setCopiedHash] = useState(false);

  useEffect(() => {
    async function fetchTrace() {
      setLoading(true);
      setErrorInfo(null);
      try {
        const res = await fetch(`${API_BASE}/trace/${encodeURIComponent(token)}`);
        if (!res.ok) {
          const errJson = await res.json().catch(() => ({}));
          if (res.status === 410) {
            setErrorInfo({
              title: `QR ${errJson.qr_status || 'REVOKED'}`,
              message: errJson.detail || 'This QR code has been revoked or disabled.',
              errorCode: errJson.error_code || 'QR_REVOKED',
              qrStatus: errJson.qr_status || 'REVOKED',
              batchId: errJson.batch_id,
              revokedAt: errJson.revoked_at,
              revokedReason: errJson.revoked_reason,
              activeTokenReplaced: errJson.active_token_replaced,
            });
          } else {
            setErrorInfo({
              title: t('trace.notFoundTitle'),
              message: errJson.detail || t('trace.notFoundTitle'),
              errorCode: 'INVALID_QR_TOKEN',
            });
          }
          return;
        }
        const json = await res.json();
        setData(json);
      } catch {
        setErrorInfo({
          title: t('trace.notFoundTitle'),
          message: t('auth.connectionFailed'),
        });
      } finally {
        setLoading(false);
      }
    }
    fetchTrace();
  }, [token]);

  function copyHash() {
    if (data?.cryptographic_hash) {
      navigator.clipboard.writeText(data.cryptographic_hash);
      setCopiedHash(true);
      setTimeout(() => setCopiedHash(false), 2000);
    }
  }

  function handlePrintCertificate() {
    window.print();
  }

  if (loading) {
    return (
      <div className="min-h-screen bg-slate-50 flex items-center justify-center p-6">
        <div className="text-center">
          <div className="w-12 h-12 border-4 border-emerald-600 border-t-transparent rounded-full animate-spin mx-auto mb-4"></div>
          <p className="text-slate-800 text-sm font-bold">{t('trace.verifyingTitle')}</p>
          <p className="text-slate-400 text-xs mt-1">{t('trace.verifyingSub')}</p>
        </div>
      </div>
    );
  }

  if (errorInfo || !data) {
    const isRevokedOrDisabled = errorInfo?.errorCode === 'QR_REVOKED' || errorInfo?.errorCode === 'QR_DISABLED';
    return (
      <div className="min-h-screen bg-slate-50 flex items-center justify-center p-6">
        <div className="max-w-md w-full bg-white rounded-3xl p-8 border border-slate-200 text-center shadow-sm space-y-4">
          <div
            className={`w-14 h-14 rounded-2xl flex items-center justify-center mx-auto border ${
              isRevokedOrDisabled
                ? 'bg-amber-50 text-amber-700 border-amber-200'
                : 'bg-rose-50 text-rose-600 border-rose-100'
            }`}
          >
            {isRevokedOrDisabled ? <ShieldAlert className="w-6 h-6" /> : <X className="w-6 h-6" />}
          </div>
          <div>
            <h2 className="text-xl font-extrabold text-slate-900">
              {errorInfo?.title || t('trace.notFoundTitle')}
            </h2>
            <p className="text-slate-600 text-xs mt-2 leading-relaxed">
              {errorInfo?.message}
            </p>
          </div>

          {isRevokedOrDisabled && (
            <div className="p-3.5 rounded-2xl bg-amber-50 border border-amber-200 text-left text-xs space-y-1">
              {errorInfo?.batchId && (
                <div>
                  <span className="text-amber-800 font-semibold">{t('trace.batchCodeLabel')}:</span>{' '}
                  <span className="font-mono font-bold text-slate-900">{errorInfo.batchId}</span>
                </div>
              )}
              {errorInfo?.revokedReason && (
                <div>
                  <span className="text-amber-800 font-semibold">Reason:</span>{' '}
                  <span className="text-slate-800">{errorInfo.revokedReason}</span>
                </div>
              )}
              {errorInfo?.revokedAt && (
                <div>
                  <span className="text-amber-800 font-semibold">Timestamp:</span>{' '}
                  <span className="text-slate-700">{formatDateTime(errorInfo.revokedAt)}</span>
                </div>
              )}
            </div>
          )}

          <div className="flex flex-wrap items-center justify-center gap-3 pt-2">
            <Link
              href="/trace"
              className="px-5 py-2.5 rounded-xl bg-emerald-700 hover:bg-emerald-800 text-white font-bold text-xs transition"
            >
              {t('trace.verifyAnother')}
            </Link>
            <Link
              href="/"
              className="px-5 py-2.5 rounded-xl border border-slate-200 hover:bg-slate-50 text-slate-700 font-bold text-xs transition"
            >
              {t('common.backToHome')}
            </Link>
          </div>
        </div>
      </div>
    );
  }

  const isFullyVerified = data.is_verified && data.is_hash_verified;

  return (
    <div className="min-h-screen bg-slate-50 flex flex-col justify-between">
      <Navbar
        portalName={t('trace.certPortalName')}
        portalSubtitle={t('trace.certPortalSub')}
        portalBadge="QR"
        headerColorClass="bg-emerald-800"
      />

      <main className="max-w-4xl mx-auto px-4 sm:px-6 py-8 flex-1 w-full space-y-8">
        {!isFullyVerified && (
          <div className="p-4 rounded-2xl bg-amber-50 border border-amber-300 text-amber-950 flex items-start gap-3 text-xs">
            <AlertTriangle className="w-5 h-5 text-amber-700 shrink-0 mt-0.5" />
            <div>
              <p className="font-extrabold">{t('trace.unverifiedNoticeTitle', { status: data.verification_status })}</p>
              <p className="mt-0.5 text-amber-900">{t('trace.unverifiedNoticeDesc')}</p>
            </div>
          </div>
        )}

        {/* Verification Certificate Header */}
        <div className="bg-white rounded-3xl border border-emerald-200 p-6 sm:p-8 shadow-sm relative overflow-hidden">
          <div className="absolute top-0 right-0 w-48 h-48 bg-emerald-50 rounded-full blur-3xl -z-0 opacity-60"></div>

          <div className="relative z-10 flex flex-col sm:flex-row justify-between items-start sm:items-center gap-4 pb-6 border-b border-slate-100">
            <div>
              <div className="flex flex-wrap items-center gap-2">
                <span
                  className={`w-2.5 h-2.5 rounded-full ${
                    isFullyVerified ? 'bg-emerald-600 animate-pulse' : 'bg-amber-500'
                  }`}
                ></span>
                <span
                  className={`text-3xs uppercase tracking-widest font-extrabold px-2.5 py-1 rounded-full border ${
                    isFullyVerified
                      ? 'text-emerald-800 bg-emerald-100/80 border-emerald-300'
                      : 'text-amber-900 bg-amber-100/80 border-amber-300'
                  }`}
                >
                  {data.verification_badge}
                </span>
                <Badge variant={data.qr_status === 'ACTIVE' ? 'success' : 'danger'}>
                  QR: {t(`status.${data.qr_status}`) !== `status.${data.qr_status}` ? t(`status.${data.qr_status}`) : data.qr_status}
                </Badge>
              </div>
              <h1 className="text-2xl sm:text-3xl font-extrabold text-slate-900 mt-2 tracking-tight">
                {data.crop_name} {data.variety ? `— ${data.variety}` : ''}
              </h1>
              <p className="text-xs text-slate-500 mt-0.5">
                {t('trace.categoryLabel')}: <strong className="text-slate-700">{data.product_category}</strong> •{' '}
                {t('trace.batchCodeLabel')}: <strong className="font-mono text-emerald-800 font-extrabold">{data.batch_id}</strong> •{' '}
                {t('trace.statusLabel')}: <strong className="text-slate-700">{data.status}</strong>
              </p>
            </div>

            <div className="text-left sm:text-right">
              <StatusBadge status={data.quality_grade || 'PENDING'} />
              <p className="text-3xs text-slate-400 mt-1.5 font-mono">
                {t('trace.harvestPeriod')}: {data.harvest_period}
              </p>
              {data.harvest_dates && data.harvest_dates.length > 0 && (
                <p className="text-3xs text-slate-400 font-mono">
                  {t('trace.harvestDates')}: {data.harvest_dates.join(', ')}
                </p>
              )}
            </div>
          </div>

          <div className="grid grid-cols-2 sm:grid-cols-4 gap-4 pt-6 text-xs">
            <div className="bg-slate-50 p-3.5 rounded-2xl border border-slate-100">
              <span className="text-3xs font-bold uppercase tracking-wider text-slate-400 block">
                {t('trace.totalBatchQty')}
              </span>
              <p className="text-base font-extrabold text-slate-900 mt-1">
                {data.total_quantity} {data.measurement_unit}
              </p>
            </div>

            <div className="bg-slate-50 p-3.5 rounded-2xl border border-slate-100">
              <span className="text-3xs font-bold uppercase tracking-wider text-slate-400 block">
                {t('trace.contributingProducers')}
              </span>
              <p className="text-base font-extrabold text-slate-900 mt-1">
                {t('trace.registeredCount', { count: data.origins?.length || data.contributing_farms_count || 0 })}
              </p>
            </div>

            <div className="bg-slate-50 p-3.5 rounded-2xl border border-slate-100">
              <span className="text-3xs font-bold uppercase tracking-wider text-slate-400 block">
                {t('trace.geographicOrigin')}
              </span>
              <p className="text-base font-extrabold text-slate-900 mt-1 truncate">
                {data.origin_region}
              </p>
            </div>

            <div className="bg-slate-50 p-3.5 rounded-2xl border border-slate-100">
              <span className="text-3xs font-bold uppercase tracking-wider text-slate-400 block">
                {t('trace.associatedFpo')}
              </span>
              <p className="text-base font-extrabold text-emerald-800 mt-1 truncate" title={data.fpo_name}>
                {data.fpo_name}
              </p>
              {data.fpo_code && (
                <span className="text-3xs text-slate-400 font-mono">{data.fpo_code}</span>
              )}
            </div>
          </div>

          {data.verification_remarks && (
            <div className="mt-4 p-3.5 rounded-2xl bg-emerald-50/60 border border-emerald-200 text-xs text-emerald-950">
              <span className="font-bold">{t('trace.qualitySummary')} </span>
              <span>{data.verification_remarks}</span>
            </div>
          )}

          <div className="mt-6 p-4 bg-emerald-950 text-emerald-100 rounded-2xl border border-emerald-800 flex flex-col sm:flex-row justify-between items-start sm:items-center gap-3 text-xs">
            <div className="space-y-1 overflow-hidden">
              <span className="text-3xs font-extrabold uppercase tracking-widest text-emerald-400 flex items-center gap-1.5">
                <ShieldCheck className="w-3.5 h-3.5" />
                <span>
                  {t('trace.merkleTitle', {
                    algo: data.hash_algorithm || 'SHA-256',
                    state: data.is_hash_verified ? t('trace.verifiedIntegrity') : t('trace.unverifiedUnavailable'),
                  })}
                </span>
              </span>
              <p className="font-mono text-3xs text-emerald-300 break-all">
                {data.cryptographic_hash || t('trace.unverifiedUnavailable')}
              </p>
            </div>
            {data.cryptographic_hash && (
              <button
                onClick={copyHash}
                className="px-3 py-1.5 rounded-lg bg-emerald-800 hover:bg-emerald-700 text-white font-bold text-3xs whitespace-nowrap transition inline-flex items-center gap-1"
              >
                {copiedHash ? (
                  <>
                    <Check className="w-3 h-3" />
                    <span>{t('common.copied')}</span>
                  </>
                ) : (
                  <>
                    <Copy className="w-3 h-3" />
                    <span>{t('trace.copyProof')}</span>
                  </>
                )}
              </button>
            )}
          </div>
        </div>

        {/* Contributing Smallholders Section */}
        <div className="bg-white rounded-3xl border border-slate-200 p-6 sm:p-8 shadow-xs">
          <div className="mb-6 flex justify-between items-center gap-3 flex-wrap">
            <div>
              <h3 className="text-lg font-extrabold text-slate-900">{t('trace.originsTitle')}</h3>
              <p className="text-xs text-slate-500 mt-0.5">
                {t('trace.originsDesc', { fpo: data.fpo_name })}
              </p>
            </div>
            <span className="text-xs font-bold bg-emerald-50 text-emerald-800 px-3 py-1 rounded-full border border-emerald-200">
              {t('trace.originRecordsCount', { count: data.origins?.length || 0 })}
            </span>
          </div>

          <div className="grid grid-cols-1 sm:grid-cols-2 md:grid-cols-3 gap-4">
            {data.origins?.map((org, idx) => (
              <div
                key={idx}
                className="p-4 bg-slate-50 rounded-2xl border border-slate-200 flex flex-col justify-between hover:border-emerald-300 transition"
              >
                <div>
                  <div className="flex justify-between items-start mb-2">
                    <span className="w-8 h-8 rounded-xl bg-emerald-100 text-emerald-800 flex items-center justify-center">
                      <User className="w-4 h-4 text-emerald-800" />
                    </span>
                    <Badge variant={org.is_verified ? 'success' : 'warning'}>
                      {org.quality_grade || t('trace.unverifiedUnavailable')}
                    </Badge>
                  </div>
                  <h4 className="font-extrabold text-slate-900 text-sm">{org.farmer_display_name}</h4>
                  <p className="text-xs text-slate-600 mt-0.5">
                    {org.village ? `${org.village}, ` : ''}
                    {org.district}
                  </p>
                  <p className="text-3xs text-slate-400">{org.state}</p>
                </div>

                <div className="mt-4 pt-3 border-t border-slate-200/60 flex justify-between text-3xs gap-2">
                  <span className="text-slate-500 font-medium">
                    {org.crop}
                    {org.variety ? ` (${org.variety})` : ''}
                  </span>
                  <span className="font-bold text-emerald-700">{org.harvest_date || org.harvest_month_year}</span>
                </div>
              </div>
            ))}
          </div>
        </div>

        {/* Supply Chain Journey Timeline */}
        <div className="bg-white rounded-3xl border border-slate-200 p-6 sm:p-8 shadow-xs">
          <div className="mb-6">
            <h3 className="text-lg font-extrabold text-slate-900">{t('trace.timelineTitle')}</h3>
            <p className="text-xs text-slate-500 mt-0.5">{t('trace.timelineDesc')}</p>
          </div>

          <div className="relative pl-6 space-y-8 before:absolute before:left-2 before:top-2 before:bottom-2 before:w-0.5 before:bg-emerald-200">
            {data.timeline?.map((event, idx) => (
              <div key={idx} className="relative group">
                <div
                  className={`absolute -left-6 top-1 w-4 h-4 rounded-full border-2 border-white ring-2 group-hover:scale-125 transition-transform ${
                    event.verified !== false
                      ? 'bg-emerald-600 ring-emerald-200'
                      : 'bg-amber-500 ring-amber-200'
                  }`}
                />

                <div>
                  <div className="flex items-center gap-2 flex-wrap">
                    <span className="text-3xs font-extrabold uppercase tracking-wider text-emerald-800 bg-emerald-50 px-2 py-0.5 rounded border border-emerald-200">
                      {t('trace.stagePrefix', { num: idx + 1 })} • {event.stage}
                    </span>
                    <span className="text-3xs text-slate-400 font-mono">
                      {formatDateTime(event.timestamp)}
                    </span>
                  </div>

                  <h4 className="text-sm font-extrabold text-slate-900 mt-1">{event.title}</h4>
                  <p className="text-xs text-slate-600 mt-1 max-w-2xl leading-relaxed">
                    {event.description}
                  </p>
                  <p className="text-3xs text-slate-400 font-medium mt-1 flex items-center gap-1">
                    <MapPin className="w-3 h-3 text-slate-400 shrink-0 inline" />
                    <span>{event.location}</span>
                  </p>
                </div>
              </div>
            ))}
          </div>
        </div>

        {/* Scannable QR Code & Print / Download Box */}
        <div className="bg-slate-900 text-white rounded-3xl p-6 sm:p-8 flex flex-col md:flex-row items-center justify-between gap-6 shadow-sm">
          <div className="flex flex-col sm:flex-row items-center gap-5 text-center sm:text-left">
            <div className="bg-white p-2.5 rounded-2xl shrink-0">
              <img
                src={`${API_BASE}/trace/${data.public_token}/qr-png`}
                alt={`Scannable QR for ${data.batch_id}`}
                className="w-28 h-28 object-contain"
              />
            </div>
            <div className="space-y-1.5">
              <span className="text-3xs uppercase tracking-widest font-extrabold text-emerald-400 inline-flex items-center gap-1.5">
                <QrCode className="w-3.5 h-3.5" />
                <span>{data.qr_code_id || 'QR'} • {t('trace.scansLabel', { count: data.scan_count })}</span>
              </span>
              <h4 className="text-lg sm:text-xl font-extrabold text-white">
                {t('trace.downloadPrintTitle')}
              </h4>
              <p className="text-xs text-slate-300 max-w-md font-mono break-all">
                {data.public_trace_url || `/trace/${data.public_token}`}
              </p>
            </div>
          </div>

          <div className="flex flex-wrap items-center justify-center gap-2.5 shrink-0">
            <a
              href={`${API_BASE}/trace/${data.public_token}/qr-png?download=1&labeled=1`}
              download={`kisan-passport-${data.batch_id}-label.png`}
              className="px-4 py-2.5 rounded-xl bg-emerald-600 hover:bg-emerald-500 text-white font-bold text-xs transition shadow-xs inline-flex items-center gap-1.5"
            >
              <Download className="w-3.5 h-3.5" />
              <span>{t('trace.pngLabelBtn')}</span>
            </a>
            <a
              href={`${API_BASE}/trace/${data.public_token}/qr-svg?download=1`}
              download={`kisan-passport-${data.batch_id}.svg`}
              className="px-4 py-2.5 rounded-xl bg-slate-800 hover:bg-slate-700 text-white border border-slate-700 font-bold text-xs transition inline-flex items-center gap-1.5"
            >
              <Download className="w-3.5 h-3.5" />
              <span>{t('trace.svgBtn')}</span>
            </a>
            <button
              type="button"
              onClick={handlePrintCertificate}
              className="px-4 py-2.5 rounded-xl bg-white text-slate-900 hover:bg-slate-100 font-bold text-xs transition inline-flex items-center gap-1.5"
            >
              <Printer className="w-3.5 h-3.5" />
              <span>{t('trace.printBtn')}</span>
            </button>
          </div>
        </div>
      </main>

      <footer className="mt-12 py-6 border-t border-slate-200 text-center text-xs text-slate-500">
        <p>{t('home.footerCopyright')}</p>
      </footer>
    </div>
  );
}
