'use client';

import React, { useState } from 'react';
import Link from 'next/link';
import { cn } from '@/lib/utils';
import { AlertCircle } from 'lucide-react';
import { useTranslation } from '@/lib/i18n';
import { LanguageSelector } from '@/components/ui/LanguageSelector';

interface AuthCardProps {
  title: string;
  subtitle: string;
  roleBadgeText?: string;
  roleIconText?: string;
  accent?: 'emerald' | 'blue' | 'purple' | 'slate';
  demoCredentials?: { phone: string; pass: string; label: string };
  onSubmit: (phone: string, pass: string) => Promise<void>;
  error?: string | null;
  loading?: boolean;
}

export function AuthCard({
  title,
  subtitle,
  roleBadgeText,
  roleIconText = 'KP',
  accent = 'emerald',
  demoCredentials,
  onSubmit,
  error,
  loading = false,
}: AuthCardProps) {
  const { t } = useTranslation();
  const [phone, setPhone] = useState(demoCredentials?.phone || '');
  const [password, setPassword] = useState(demoCredentials?.pass || '');

  const accentClasses = {
    emerald: {
      avatar: 'bg-emerald-700 text-white',
      btn: 'bg-emerald-700 hover:bg-emerald-800 text-white',
      focus: 'focus:ring-emerald-500 focus:border-emerald-500',
      badge: 'bg-emerald-50 text-emerald-800 border-emerald-200',
    },
    blue: {
      avatar: 'bg-blue-800 text-white',
      btn: 'bg-blue-700 hover:bg-blue-800 text-white',
      focus: 'focus:ring-blue-500 focus:border-blue-500',
      badge: 'bg-blue-50 text-blue-800 border-blue-200',
    },
    purple: {
      avatar: 'bg-purple-800 text-white',
      btn: 'bg-purple-700 hover:bg-purple-800 text-white',
      focus: 'focus:ring-purple-500 focus:border-purple-500',
      badge: 'bg-purple-50 text-purple-800 border-purple-200',
    },
    slate: {
      avatar: 'bg-slate-900 text-white',
      btn: 'bg-slate-900 hover:bg-slate-800 text-white',
      focus: 'focus:ring-slate-500 focus:border-slate-500',
      badge: 'bg-slate-100 text-slate-800 border-slate-200',
    },
  }[accent];

  async function handleSubmit(e: React.FormEvent) {
    e.preventDefault();
    await onSubmit(phone, password);
  }

  function fillDemo() {
    if (demoCredentials) {
      setPhone(demoCredentials.phone);
      setPassword(demoCredentials.pass);
    }
  }

  return (
    <div className="min-h-screen bg-slate-50 flex items-center justify-center p-6">
      <div className="max-w-md w-full bg-white rounded-3xl p-8 border border-slate-200 shadow-sm animate-in fade-in zoom-in-95 duration-200">
        <div className="flex justify-end mb-3">
          <LanguageSelector variant="light" />
        </div>

        <div className="text-center mb-6">
          <div
            className={cn(
              'w-14 h-14 font-extrabold text-xl rounded-2xl flex items-center justify-center mx-auto mb-3 shadow-xs',
              accentClasses.avatar
            )}
          >
            {roleIconText}
          </div>
          {roleBadgeText && (
            <span
              className={cn(
                'inline-block text-3xs uppercase font-extrabold px-2.5 py-0.5 rounded-full border mb-2',
                accentClasses.badge
              )}
            >
              {roleBadgeText}
            </span>
          )}
          <h2 className="text-xl sm:text-2xl font-extrabold text-slate-900">{title}</h2>
          <p className="text-xs text-slate-500 mt-1">{subtitle}</p>
        </div>

        {demoCredentials && (
          <div className="mb-5 p-3.5 bg-slate-50 border border-slate-200 rounded-2xl text-xs flex items-center justify-between gap-2">
            <div>
              <p className="font-bold text-slate-800">{demoCredentials.label}</p>
              <p className="text-3xs text-slate-500 mt-0.5 font-mono">
                {t('auth.demoPhone')}: {demoCredentials.phone} • {t('auth.demoPass')}: {demoCredentials.pass}
              </p>
            </div>
            <button
              type="button"
              onClick={fillDemo}
              className="px-2.5 py-1 bg-white border border-slate-300 hover:border-slate-400 rounded-lg text-3xs font-bold text-slate-700 shadow-2xs transition shrink-0"
            >
              {t('auth.autoFill')}
            </button>
          </div>
        )}

        {error && (
          <div className="mb-4 p-3.5 bg-red-50 border border-red-200 text-red-800 text-xs rounded-xl flex items-center gap-2">
            <AlertCircle className="w-4 h-4 shrink-0 text-red-600" />
            <span>{error}</span>
          </div>
        )}

        <form onSubmit={handleSubmit} className="space-y-4">
          <div>
            <label className="block text-xs font-bold uppercase tracking-wider text-slate-700 mb-1.5">
              {t('auth.authorizedMobile')}
            </label>
            <input
              type="text"
              required
              value={phone}
              onChange={(e) => setPhone(e.target.value)}
              placeholder={t('auth.phonePlaceholder')}
              className={cn(
                'w-full text-sm border border-slate-300 rounded-xl px-3.5 py-2.5 outline-none transition',
                accentClasses.focus
              )}
            />
          </div>

          <div>
            <label className="block text-xs font-bold uppercase tracking-wider text-slate-700 mb-1.5">
              {t('auth.password')}
            </label>
            <input
              type="password"
              required
              value={password}
              onChange={(e) => setPassword(e.target.value)}
              placeholder={t('auth.passwordPlaceholder')}
              className={cn(
                'w-full text-sm border border-slate-300 rounded-xl px-3.5 py-2.5 outline-none transition',
                accentClasses.focus
              )}
            />
          </div>

          <button
            type="submit"
            disabled={loading}
            className={cn(
              'w-full py-3 font-bold text-sm rounded-xl transition shadow-xs disabled:opacity-50',
              accentClasses.btn
            )}
          >
            {loading ? t('auth.authenticating') : t('auth.signInBtn')}
          </button>
        </form>

        <div className="mt-6 pt-5 border-t border-slate-100 text-center">
          <Link href="/" className="text-xs text-slate-500 hover:text-slate-900 font-semibold transition">
            {t('common.returnHome')}
          </Link>
        </div>
      </div>
    </div>
  );
}
