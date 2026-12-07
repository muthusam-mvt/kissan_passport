'use client';

import React from 'react';
import Link from 'next/link';
import { cn } from '@/lib/utils';
import { useTranslation } from '@/lib/i18n';
import { LanguageSelector } from '@/components/ui/LanguageSelector';

interface NavbarProps {
  portalName?: string;
  portalSubtitle?: string;
  portalBadge?: string;
  userFullName?: string | null;
  userRole?: string | null;
  onLogout?: () => void;
  headerColorClass?: string;
}

export function Navbar({
  portalName = 'Kisan Passport',
  portalSubtitle = 'FPO Operations & Quality Verification Portal • Baramati, Pune',
  portalBadge = 'KP',
  userFullName,
  userRole,
  onLogout,
  headerColorClass = 'bg-emerald-800',
}: NavbarProps) {
  const { t } = useTranslation();

  return (
    <header className={cn('text-white shadow-md sticky top-0 z-40', headerColorClass)}>
      <div className="max-w-7xl mx-auto px-6 py-4 flex items-center justify-between gap-4">
        {/* Brand Left */}
        <div className="flex items-center space-x-3">
          <Link
            href="/"
            className="text-white/80 hover:text-white text-sm font-medium mr-2 transition whitespace-nowrap"
          >
            {t('common.backToHome')}
          </Link>
          <div className="w-9 h-9 rounded-lg bg-black/20 border border-white/10 flex items-center justify-center font-bold text-white text-xs shrink-0">
            {portalBadge}
          </div>
          <div>
            <h1 className="text-base sm:text-lg font-bold tracking-tight text-white leading-tight">
              {portalName}
            </h1>
            <p className="text-xs text-white/70 line-clamp-1">{portalSubtitle}</p>
          </div>
        </div>

        {/* Right Actions */}
        <div className="flex items-center space-x-3">
          <LanguageSelector variant="dark" />
          {userFullName && (
            <span className="text-xs text-white/80 font-medium hidden sm:inline-block">
              {userFullName} {userRole && <span className="text-white/50">({userRole})</span>}
            </span>
          )}
          {onLogout && (
            <button
              onClick={onLogout}
              className="text-xs bg-black/25 hover:bg-black/40 px-3.5 py-1.5 rounded-lg text-white border border-white/20 transition font-medium whitespace-nowrap"
            >
              {t('common.signOut')}
            </button>
          )}
        </div>
      </div>
    </header>
  );
}
