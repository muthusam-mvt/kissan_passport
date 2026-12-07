'use client';

import React, { useState, useRef, useEffect } from 'react';
import { useRouter } from 'next/navigation';
import Link from 'next/link';
import { useTranslation } from '@/lib/i18n';
import { LanguageSelector } from '@/components/ui/LanguageSelector';
import {
  QrCode,
  Search,
  CheckCircle2,
  Sprout,
  Shield,
  MapPin,
  Truck,
  Camera,
  Upload,
  X,
} from 'lucide-react';

function extractTraceToken(rawValue: string): string {
  const trimmed = rawValue.trim();
  if (!trimmed) return '';
  try {
    if (trimmed.startsWith('http://') || trimmed.startsWith('https://')) {
      const u = new URL(trimmed);
      const parts = u.pathname.split('/').filter(Boolean);
      const traceIdx = parts.lastIndexOf('trace');
      if (traceIdx !== -1 && parts[traceIdx + 1]) {
        return parts[traceIdx + 1];
      }
      if (parts.length > 0) return parts[parts.length - 1];
    }
  } catch {
    // Fallback
  }
  const match = trimmed.match(/\/trace\/([^/?#]+)/i);
  if (match && match[1]) return match[1];
  return trimmed;
}

export default function TraceVerificationPage() {
  const { t } = useTranslation();
  const router = useRouter();
  const [tokenInput, setTokenInput] = useState('');
  const [inputError, setInputError] = useState('');
  const [scannerOpen, setScannerOpen] = useState(false);
  const [scannerStatus, setScannerStatus] = useState<string>('');
  const videoRef = useRef<HTMLVideoElement | null>(null);
  const streamRef = useRef<MediaStream | null>(null);
  const rafRef = useRef<number | null>(null);

  const stopCamera = () => {
    if (rafRef.current !== null) {
      cancelAnimationFrame(rafRef.current);
      rafRef.current = null;
    }
    if (streamRef.current) {
      streamRef.current.getTracks().forEach((tr) => tr.stop());
      streamRef.current = null;
    }
    setScannerOpen(false);
  };

  useEffect(() => {
    return () => {
      stopCamera();
    };
  }, []);

  const handleDecodedValue = (rawValue: string) => {
    const token = extractTraceToken(rawValue);
    if (!token) {
      setInputError(t('trace.errNoTokenInQr'));
      return;
    }
    stopCamera();
    router.push(`/trace/${encodeURIComponent(token)}`);
  };

  const startCameraScan = async () => {
    setInputError('');
    setScannerStatus(t('common.loading'));
    if (typeof navigator === 'undefined' || !navigator.mediaDevices?.getUserMedia) {
      setInputError(t('trace.errNoCamera'));
      setScannerStatus('');
      return;
    }

    try {
      const stream = await navigator.mediaDevices.getUserMedia({
        video: { facingMode: { ideal: 'environment' } },
      });
      streamRef.current = stream;
      setScannerOpen(true);

      setTimeout(() => {
        if (videoRef.current) {
          videoRef.current.srcObject = stream;
          videoRef.current.play().catch(() => {});
        }
      }, 80);

      const BarcodeDetectorCtor = (window as any).BarcodeDetector;
      if (!BarcodeDetectorCtor) {
        setScannerStatus(t('trace.errNoCamera'));
        return;
      }

      const detector = new BarcodeDetectorCtor({ formats: ['qr_code'] });
      setScannerStatus(t('trace.liveScannerTitle'));

      const scanLoop = async () => {
        if (!streamRef.current || !videoRef.current) return;
        try {
          if (videoRef.current.readyState >= 2) {
            const codes = await detector.detect(videoRef.current);
            if (codes && codes.length > 0 && codes[0].rawValue) {
              handleDecodedValue(codes[0].rawValue);
              return;
            }
          }
        } catch {
          // Continue scanning frames
        }
        rafRef.current = requestAnimationFrame(scanLoop);
      };
      rafRef.current = requestAnimationFrame(scanLoop);
    } catch {
      setInputError(t('trace.errCameraDenied'));
      setScannerStatus('');
    }
  };

  const handleImageUpload = async (e: React.ChangeEvent<HTMLInputElement>) => {
    const file = e.target.files?.[0];
    if (!file) return;
    setInputError('');

    const BarcodeDetectorCtor = (window as any).BarcodeDetector;
    if (!BarcodeDetectorCtor) {
      setInputError(t('trace.errNoCamera'));
      return;
    }

    try {
      const bitmap = await createImageBitmap(file);
      const detector = new BarcodeDetectorCtor({ formats: ['qr_code'] });
      const codes = await detector.detect(bitmap);
      if (codes && codes.length > 0 && codes[0].rawValue) {
        handleDecodedValue(codes[0].rawValue);
      } else {
        setInputError(t('trace.errNoQrInImage'));
      }
    } catch {
      setInputError(t('trace.errNoQrInImage'));
    }
  };

  const handleTraceSubmit = (e: React.FormEvent) => {
    e.preventDefault();
    const trimmed = extractTraceToken(tokenInput);
    if (!trimmed) {
      setInputError(t('trace.errInvalidTokenInput'));
      return;
    }
    setInputError('');
    router.push(`/trace/${encodeURIComponent(trimmed)}`);
  };

  return (
    <div className="min-h-screen bg-slate-50 flex flex-col font-sans text-slate-800 antialiased selection:bg-emerald-100 selection:text-emerald-900">
      <header className="sticky top-0 z-50 bg-emerald-950/95 backdrop-blur-md border-b border-emerald-900 shadow-sm text-white">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 h-16 flex items-center justify-between gap-4">
          <Link href="/" className="flex items-center space-x-3 group">
            <div className="w-9 h-9 rounded-xl bg-emerald-600/90 border border-emerald-500/40 flex items-center justify-center font-bold text-white text-sm shadow-inner group-hover:bg-emerald-500 transition">
              <Sprout className="w-5 h-5 text-emerald-100" />
            </div>
            <div>
              <div className="flex items-center gap-1.5">
                <span className="font-bold text-base sm:text-lg tracking-tight text-white leading-none">
                  {t('common.brandName')}
                </span>
                <span className="text-emerald-400 font-semibold text-xs sm:text-sm leading-none hidden sm:inline">
                  — Kisan Passport
                </span>
              </div>
              <p className="text-[11px] text-emerald-300/80 tracking-wide font-medium hidden sm:block">
                {t('common.brandTagline')}
              </p>
            </div>
          </Link>

          <div className="flex items-center space-x-4">
            <LanguageSelector variant="dark" />
            <Link
              href="/"
              className="text-xs text-emerald-200/90 hover:text-white font-medium transition"
            >
              {t('common.backToHome')}
            </Link>
          </div>
        </div>
      </header>

      <main className="flex-1 w-full max-w-5xl mx-auto px-4 sm:px-6 lg:px-8 py-12 sm:py-16 space-y-10">
        <div className="flex items-center justify-between text-xs text-slate-500">
          <div className="flex items-center space-x-2">
            <Link href="/" className="hover:text-emerald-700 transition">{t('common.backToHome').replace('← ', '')}</Link>
            <span>/</span>
            <span className="text-slate-800 font-semibold">{t('trace.pageBreadcrumb')}</span>
          </div>
          <span className="inline-flex items-center gap-1 text-emerald-700 bg-emerald-50 border border-emerald-200 px-2.5 py-0.5 rounded-full font-mono text-3xs font-semibold">
            <CheckCircle2 className="w-3 h-3 text-emerald-600" />
            {t('trace.liveEngineBadge')}
          </span>
        </div>

        <div className="bg-white rounded-3xl border border-slate-200 shadow-xl p-6 sm:p-10 transition">
          <div className="flex flex-col md:flex-row md:items-center justify-between gap-6 pb-6 border-b border-slate-100">
            <div className="space-y-1.5">
              <div className="inline-flex items-center gap-1.5 px-2.5 py-0.5 rounded-md text-2xs font-bold uppercase tracking-wider bg-amber-50 text-amber-800 border border-amber-200/60">
                <QrCode className="w-3 h-3 text-amber-600" />
                {t('trace.publicBadge')}
              </div>
              <h1 className="text-2xl sm:text-3xl font-extrabold text-slate-900 tracking-tight">
                {t('trace.verifyTitle')}
              </h1>
              <p className="text-xs sm:text-sm text-slate-500 max-w-2xl leading-relaxed">
                {t('trace.verifySubtitle')}
              </p>
            </div>

            <div className="shrink-0 flex items-center gap-2">
              <span className="text-xs text-slate-500 font-medium">{t('trace.sampleToken')}</span>
              <button
                type="button"
                onClick={() => {
                  setTokenInput('soya-baramati-2026-demo');
                  setInputError('');
                }}
                className="px-3 py-1.5 rounded-lg bg-slate-100 hover:bg-slate-200 text-slate-800 text-xs font-mono font-semibold transition border border-slate-200"
              >
                soya-baramati-2026-demo
              </button>
            </div>
          </div>

          <form onSubmit={handleTraceSubmit} className="mt-8 space-y-4">
            <div className="flex flex-col sm:flex-row items-stretch gap-3">
              <div className="relative flex-1">
                <div className="absolute inset-y-0 left-0 pl-3.5 flex items-center pointer-events-none text-slate-400">
                  <Search className="w-4 h-4" />
                </div>
                <input
                  type="text"
                  value={tokenInput}
                  onChange={(e) => {
                    setTokenInput(e.target.value);
                    if (inputError) setInputError('');
                  }}
                  placeholder={t('trace.tokenPlaceholder')}
                  className="w-full pl-10 pr-4 py-3.5 rounded-xl border border-slate-200 bg-slate-50 text-sm text-slate-900 placeholder:text-slate-400 focus:bg-white focus:outline-none focus:ring-2 focus:ring-emerald-600 focus:border-transparent transition"
                />
              </div>
              <button
                type="submit"
                className="px-7 py-3.5 rounded-xl bg-emerald-800 hover:bg-emerald-900 text-white font-bold text-sm transition shadow-xs flex items-center justify-center gap-2 shrink-0"
              >
                <Search className="w-4 h-4" />
                <span>{t('trace.verifyBtn')}</span>
              </button>
            </div>

            <div className="flex flex-wrap items-center gap-3">
              <button
                type="button"
                onClick={scannerOpen ? stopCamera : startCameraScan}
                className="inline-flex items-center gap-2 px-4 py-2 rounded-xl bg-amber-600 hover:bg-amber-700 text-white font-bold text-xs transition shadow-2xs"
              >
                <Camera className="w-4 h-4" />
                <span>{scannerOpen ? t('trace.closeCameraBtn') : t('trace.scanCameraBtn')}</span>
              </button>

              <label className="inline-flex items-center gap-2 px-4 py-2 rounded-xl bg-slate-100 hover:bg-slate-200 text-slate-800 border border-slate-200 font-bold text-xs transition cursor-pointer">
                <Upload className="w-4 h-4" />
                <span>{t('trace.uploadQrBtn')}</span>
                <input
                  type="file"
                  accept="image/*"
                  capture="environment"
                  onChange={handleImageUpload}
                  className="hidden"
                />
              </label>
            </div>

            {inputError && (
              <p className="text-xs text-rose-600 font-medium">{inputError}</p>
            )}
          </form>

          {scannerOpen && (
            <div className="mt-6 p-4 bg-slate-900 rounded-2xl border border-slate-800 text-white space-y-3">
              <div className="flex items-center justify-between">
                <span className="text-xs font-bold text-emerald-300 flex items-center gap-2">
                  <Camera className="w-4 h-4" />
                  {t('trace.liveScannerTitle')}
                </span>
                <button
                  type="button"
                  onClick={stopCamera}
                  className="p-1 rounded-lg bg-slate-800 hover:bg-slate-700 text-slate-300"
                >
                  <X className="w-4 h-4" />
                </button>
              </div>
              <video
                ref={videoRef}
                playsInline
                muted
                className="w-full max-h-72 rounded-xl bg-black object-cover"
              />
              {scannerStatus && (
                <p className="text-3xs text-slate-300">{scannerStatus}</p>
              )}
            </div>
          )}

          <div className="mt-8 pt-6 border-t border-slate-100 grid grid-cols-2 sm:grid-cols-4 gap-4 text-xs">
            <div className="flex items-center gap-2 text-slate-600">
              <CheckCircle2 className="w-4 h-4 text-emerald-600 shrink-0" />
              <span>{t('trace.guar1')}</span>
            </div>
            <div className="flex items-center gap-2 text-slate-600">
              <CheckCircle2 className="w-4 h-4 text-emerald-600 shrink-0" />
              <span>{t('trace.guar2')}</span>
            </div>
            <div className="flex items-center gap-2 text-slate-600">
              <CheckCircle2 className="w-4 h-4 text-emerald-600 shrink-0" />
              <span>{t('trace.guar3')}</span>
            </div>
            <div className="flex items-center gap-2 text-slate-600">
              <CheckCircle2 className="w-4 h-4 text-emerald-600 shrink-0" />
              <span>{t('trace.guar4')}</span>
            </div>
          </div>
        </div>

        <div className="grid grid-cols-1 md:grid-cols-3 gap-6 pt-2">
          <div className="bg-white rounded-2xl border border-slate-200 p-5 shadow-xs space-y-2">
            <div className="w-9 h-9 rounded-xl bg-emerald-50 text-emerald-700 flex items-center justify-center font-bold">
              <MapPin className="w-4 h-4" />
            </div>
            <h3 className="text-xs font-bold text-slate-900">{t('trace.guide1Title')}</h3>
            <p className="text-2xs text-slate-600 leading-relaxed">{t('trace.guide1Desc')}</p>
          </div>

          <div className="bg-white rounded-2xl border border-slate-200 p-5 shadow-xs space-y-2">
            <div className="w-9 h-9 rounded-xl bg-blue-50 text-blue-700 flex items-center justify-center font-bold">
              <Shield className="w-4 h-4" />
            </div>
            <h3 className="text-xs font-bold text-slate-900">{t('trace.guide2Title')}</h3>
            <p className="text-2xs text-slate-600 leading-relaxed">{t('trace.guide2Desc')}</p>
          </div>

          <div className="bg-white rounded-2xl border border-slate-200 p-5 shadow-xs space-y-2">
            <div className="w-9 h-9 rounded-xl bg-purple-50 text-purple-700 flex items-center justify-center font-bold">
              <Truck className="w-4 h-4" />
            </div>
            <h3 className="text-xs font-bold text-slate-900">{t('trace.guide3Title')}</h3>
            <p className="text-2xs text-slate-600 leading-relaxed">{t('trace.guide3Desc')}</p>
          </div>
        </div>
      </main>

      <footer className="mt-16 bg-slate-950 text-slate-400 text-xs border-t border-slate-800 py-8">
        <div className="max-w-5xl mx-auto px-4 sm:px-6 lg:px-8 flex flex-col sm:flex-row items-center justify-between gap-4 text-3xs text-slate-500">
          <p>{t('home.footerCopyright')}</p>
          <div className="flex items-center space-x-4">
            <Link href="/" className="hover:text-emerald-400 transition">{t('common.backToHome').replace('← ', '')}</Link>
            <Link href="/fpo" className="hover:text-emerald-400 transition">{t('home.footerFpo')}</Link>
            <Link href="/buyer" className="hover:text-emerald-400 transition">{t('home.footerBuyer')}</Link>
            <Link href="/admin" className="hover:text-emerald-400 transition">{t('home.footerAdmin')}</Link>
          </div>
        </div>
      </footer>
    </div>
  );
}
