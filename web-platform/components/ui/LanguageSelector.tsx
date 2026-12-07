'use client';

import React from 'react';
import { Globe } from 'lucide-react';
import { SUPPORTED_LANGUAGES, LanguageCode, useTranslation } from '@/lib/i18n';
import { cn } from '@/lib/utils';

interface LanguageSelectorProps {
  variant?: 'dark' | 'light';
  className?: string;
}

export function LanguageSelector({ variant = 'dark', className }: LanguageSelectorProps) {
  const { language, setLanguage, t } = useTranslation();

  return (
    <div
      className={cn(
        'inline-flex items-center gap-1.5 rounded-lg border px-2 py-1 text-xs transition',
        variant === 'dark'
          ? 'bg-black/25 border-white/20 text-white hover:bg-black/35'
          : 'bg-slate-50 border-slate-300 text-slate-800 hover:bg-slate-100',
        className
      )}
    >
      <Globe className={cn('w-3.5 h-3.5 shrink-0', variant === 'dark' ? 'text-emerald-300' : 'text-emerald-700')} />
      <select
        aria-label={t('common.selectLanguage')}
        value={language}
        onChange={(e) => setLanguage(e.target.value as LanguageCode)}
        className={cn(
          'bg-transparent outline-none font-semibold text-xs cursor-pointer pr-1',
          variant === 'dark' ? 'text-white [&>option]:text-slate-900' : 'text-slate-800'
        )}
      >
        {SUPPORTED_LANGUAGES.map((lang) => (
          <option key={lang.code} value={lang.code}>
            {lang.nativeName}
          </option>
        ))}
      </select>
    </div>
  );
}
