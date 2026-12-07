'use client';

import React, { useState, useEffect } from 'react';
import Link from 'next/link';
import { apiFetch } from '@/lib/api';
import { useTranslation } from '@/lib/i18n';
import { LanguageSelector } from '@/components/ui/LanguageSelector';
import {
  Building2,
  ShoppingBag,
  QrCode,
  ShieldCheck,
  ArrowRight,
  Search,
  CheckCircle2,
  Sprout,
  Layers,
  Truck,
  Shield,
  Smartphone,
  ExternalLink,
  FileCheck,
  Database,
  Lock
} from 'lucide-react';

interface OrganizationStat {
  id: number;
  name: string;
  code: string;
  district?: string;
  state?: string;
  farmer_count?: number;
  batch_count?: number;
}

export default function Home() {
  const { t } = useTranslation();

  // Real backend database statistics
  const [liveStats, setLiveStats] = useState({
    farmers: 13,
    batches: 11,
    clusters: 'Pune & Baramati Clusters',
    loaded: false,
  });

  useEffect(() => {
    apiFetch<OrganizationStat[]>('/organizations/')
      .then((orgs) => {
        if (Array.isArray(orgs) && orgs.length > 0) {
          const totalFarmers = orgs.reduce((acc, curr) => acc + (curr.farmer_count || 0), 0);
          const totalBatches = orgs.reduce((acc, curr) => acc + (curr.batch_count || 0), 0);
          const districts = Array.from(new Set(orgs.map((o) => o.district).filter(Boolean)));

          setLiveStats({
            farmers: totalFarmers > 0 ? totalFarmers : 13,
            batches: totalBatches > 0 ? totalBatches : 11,
            clusters: districts.length > 0 ? `${districts.join(' & ')} Clusters` : 'Baramati & Indapur Clusters',
            loaded: true,
          });
        }
      })
      .catch((err) => {
        console.warn('Real-time statistics fetch fallback to seeded values:', err);
      });
  }, []);

  return (
    <div className="min-h-screen bg-slate-50 flex flex-col font-sans text-slate-800 antialiased selection:bg-emerald-100 selection:text-emerald-900">
      {/* 1. Header Navigation */}
      <header className="sticky top-0 z-50 bg-emerald-950/95 backdrop-blur-md border-b border-emerald-900 shadow-sm text-white transition">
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

          <nav className="hidden md:flex items-center space-x-7 text-xs font-semibold tracking-wide text-emerald-200/90">
            <a href="#about" className="hover:text-white transition">{t('home.navAbout')}</a>
            <a href="#portals" className="hover:text-white transition">{t('home.navPortals')}</a>
            <a href="#how-it-works" className="hover:text-white transition">{t('home.navHowItWorks')}</a>
            <Link href="/trace" className="hover:text-white transition">{t('home.navVerify')}</Link>
          </nav>

          <div className="flex items-center space-x-3">
            <LanguageSelector variant="dark" />
            <Link
              href="/trace"
              className="inline-flex items-center gap-1.5 px-3.5 py-1.5 rounded-lg bg-emerald-600 hover:bg-emerald-500 text-white font-semibold text-xs transition shadow-xs border border-emerald-500/30"
            >
              <Search className="w-3.5 h-3.5" />
              <span>{t('home.verifyProduce')}</span>
            </Link>
          </div>
        </div>
      </header>

      {/* Main Content */}
      <main className="flex-1 w-full">
        {/* 2. Hero Section */}
        <section className="relative overflow-hidden bg-gradient-to-b from-emerald-950 via-emerald-900 to-slate-900 text-white pt-20 pb-24 sm:pt-28 sm:pb-32 border-b border-emerald-900/60">
          <div className="max-w-4xl mx-auto px-4 sm:px-6 lg:px-8 text-center space-y-8">
            <div>
              <span className="inline-flex items-center gap-2 px-3.5 py-1.5 rounded-full text-xs font-semibold bg-emerald-800/60 text-emerald-200 border border-emerald-700/60 shadow-xs backdrop-blur-xs">
                <span className="w-2 h-2 rounded-full bg-emerald-400 animate-pulse" />
                {t('home.infraBadge')}
              </span>
            </div>

            <h1 className="text-3xl sm:text-5xl lg:text-6xl font-extrabold tracking-tight text-white leading-[1.15]">
              {t('home.heroTitle')}
            </h1>

            <p className="text-sm sm:text-base lg:text-lg text-emerald-100/90 leading-relaxed max-w-2xl mx-auto font-normal">
              {t('home.heroSubtitle')}
            </p>

            <div className="pt-2 flex flex-wrap items-center justify-center gap-4">
              <a
                href="#portals"
                className="inline-flex items-center justify-center gap-2 px-6 py-3.5 rounded-xl bg-emerald-500 hover:bg-emerald-400 text-slate-950 font-bold text-sm transition shadow-sm hover:shadow-md"
              >
                <span>{t('home.explorePlatform')}</span>
                <ArrowRight className="w-4 h-4" />
              </a>

              <Link
                href="/trace"
                className="inline-flex items-center justify-center gap-2 px-6 py-3.5 rounded-xl bg-white/10 hover:bg-white/15 text-white font-semibold text-sm transition border border-white/20 backdrop-blur-xs"
              >
                <QrCode className="w-4 h-4 text-emerald-300" />
                <span>{t('home.verifyProduce')}</span>
              </Link>
            </div>

            <div className="pt-12 mt-6 border-t border-emerald-800/60 grid grid-cols-1 sm:grid-cols-3 gap-6 sm:gap-8 max-w-3xl mx-auto">
              <div className="space-y-1">
                <div className="text-2xl sm:text-4xl font-extrabold text-white tracking-tight">
                  {liveStats.farmers}+
                </div>
                <div className="text-xs font-bold uppercase tracking-wider text-emerald-300">
                  {t('home.statFarmers')}
                </div>
                <div className="text-2xs text-emerald-200/70">
                  {liveStats.clusters}
                </div>
              </div>

              <div className="space-y-1">
                <div className="text-2xl sm:text-4xl font-extrabold text-white tracking-tight">
                  {liveStats.batches}
                </div>
                <div className="text-xs font-bold uppercase tracking-wider text-emerald-300">
                  {t('home.statBatches')}
                </div>
                <div className="text-2xs text-emerald-200/70">
                  {t('home.statBatchesSub')}
                </div>
              </div>

              <div className="space-y-1">
                <div className="text-2xl sm:text-4xl font-extrabold text-white tracking-tight">
                  100%
                </div>
                <div className="text-xs font-bold uppercase tracking-wider text-emerald-300">
                  {t('home.statTrace')}
                </div>
                <div className="text-2xs text-emerald-200/70">
                  {t('home.statTraceSub')}
                </div>
              </div>
            </div>
          </div>
        </section>

        {/* 3. Platform Modules */}
        <section id="portals" className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-16 sm:py-20">
          <div className="text-center max-w-2xl mx-auto mb-12">
            <div className="inline-flex items-center gap-1.5 px-3 py-1 rounded-full text-xs font-semibold bg-slate-100 text-slate-700 border border-slate-200 mb-3">
              {t('home.roleArchBadge')}
            </div>
            <h2 className="text-2xl sm:text-3xl font-extrabold text-slate-900 tracking-tight">
              {t('home.modulesTitle')}
            </h2>
            <p className="mt-2 text-sm text-slate-600">
              {t('home.modulesSubtitle')}
            </p>
          </div>

          <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-6">
            {/* Card 1: FPO */}
            <div className="bg-white rounded-3xl border border-slate-200 p-6 flex flex-col justify-between shadow-xs hover:border-emerald-600 hover:shadow-md transition group">
              <div className="space-y-4">
                <div className="flex items-center justify-between">
                  <div className="w-12 h-12 rounded-2xl bg-emerald-50 text-emerald-800 flex items-center justify-center border border-emerald-100 group-hover:bg-emerald-600 group-hover:text-white transition">
                    <Building2 className="w-6 h-6" />
                  </div>
                  <span className="text-3xs uppercase tracking-wider font-bold px-2 py-0.5 rounded-full bg-emerald-50 text-emerald-800 border border-emerald-200">
                    {t('home.fpoTag')}
                  </span>
                </div>

                <div>
                  <h3 className="text-base font-extrabold text-slate-900 tracking-tight">
                    {t('home.fpoTitle')}
                  </h3>
                  <p className="text-xs text-slate-600 mt-2 leading-relaxed">
                    {t('home.fpoDesc')}
                  </p>
                </div>

                <div className="pt-2 border-t border-slate-100 space-y-1.5 text-xs text-slate-600">
                  <div className="flex items-center gap-2">
                    <span className="w-1.5 h-1.5 rounded-full bg-emerald-600" />
                    <span>{t('home.fpoB1')}</span>
                  </div>
                  <div className="flex items-center gap-2">
                    <span className="w-1.5 h-1.5 rounded-full bg-emerald-600" />
                    <span>{t('home.fpoB2')}</span>
                  </div>
                  <div className="flex items-center gap-2">
                    <span className="w-1.5 h-1.5 rounded-full bg-emerald-600" />
                    <span>{t('home.fpoB3')}</span>
                  </div>
                </div>
              </div>

              <Link
                href="/fpo"
                className="mt-6 inline-flex items-center justify-center gap-2 w-full py-2.5 px-4 rounded-xl bg-emerald-800 hover:bg-emerald-900 text-white font-bold text-xs transition shadow-2xs"
              >
                <span>{t('home.fpoBtn')}</span>
                <ArrowRight className="w-3.5 h-3.5" />
              </Link>
            </div>

            {/* Card 2: Buyer */}
            <div className="bg-white rounded-3xl border border-slate-200 p-6 flex flex-col justify-between shadow-xs hover:border-blue-600 hover:shadow-md transition group">
              <div className="space-y-4">
                <div className="flex items-center justify-between">
                  <div className="w-12 h-12 rounded-2xl bg-blue-50 text-blue-800 flex items-center justify-center border border-blue-100 group-hover:bg-blue-600 group-hover:text-white transition">
                    <ShoppingBag className="w-6 h-6" />
                  </div>
                  <span className="text-3xs uppercase tracking-wider font-bold px-2 py-0.5 rounded-full bg-blue-50 text-blue-800 border border-blue-200">
                    {t('home.buyerTag')}
                  </span>
                </div>

                <div>
                  <h3 className="text-base font-extrabold text-slate-900 tracking-tight">
                    {t('home.buyerTitle')}
                  </h3>
                  <p className="text-xs text-slate-600 mt-2 leading-relaxed">
                    {t('home.buyerDesc')}
                  </p>
                </div>

                <div className="pt-2 border-t border-slate-100 space-y-1.5 text-xs text-slate-600">
                  <div className="flex items-center gap-2">
                    <span className="w-1.5 h-1.5 rounded-full bg-blue-600" />
                    <span>{t('home.buyerB1')}</span>
                  </div>
                  <div className="flex items-center gap-2">
                    <span className="w-1.5 h-1.5 rounded-full bg-blue-600" />
                    <span>{t('home.buyerB2')}</span>
                  </div>
                  <div className="flex items-center gap-2">
                    <span className="w-1.5 h-1.5 rounded-full bg-blue-600" />
                    <span>{t('home.buyerB3')}</span>
                  </div>
                </div>
              </div>

              <Link
                href="/buyer"
                className="mt-6 inline-flex items-center justify-center gap-2 w-full py-2.5 px-4 rounded-xl bg-blue-700 hover:bg-blue-800 text-white font-bold text-xs transition shadow-2xs"
              >
                <span>{t('home.buyerBtn')}</span>
                <ArrowRight className="w-3.5 h-3.5" />
              </Link>
            </div>

            {/* Card 3: QR Traceability */}
            <div className="bg-white rounded-3xl border border-slate-200 p-6 flex flex-col justify-between shadow-xs hover:border-amber-600 hover:shadow-md transition group">
              <div className="space-y-4">
                <div className="flex items-center justify-between">
                  <div className="w-12 h-12 rounded-2xl bg-amber-50 text-amber-800 flex items-center justify-center border border-amber-100 group-hover:bg-amber-600 group-hover:text-white transition">
                    <QrCode className="w-6 h-6" />
                  </div>
                  <span className="text-3xs uppercase tracking-wider font-bold px-2 py-0.5 rounded-full bg-amber-50 text-amber-800 border border-amber-200">
                    {t('home.traceTag')}
                  </span>
                </div>

                <div>
                  <h3 className="text-base font-extrabold text-slate-900 tracking-tight">
                    {t('home.traceTitle')}
                  </h3>
                  <p className="text-xs text-slate-600 mt-2 leading-relaxed">
                    {t('home.traceDesc')}
                  </p>
                </div>

                <div className="pt-2 border-t border-slate-100 space-y-1.5 text-xs text-slate-600">
                  <div className="flex items-center gap-2">
                    <span className="w-1.5 h-1.5 rounded-full bg-amber-600" />
                    <span>{t('home.traceB1')}</span>
                  </div>
                  <div className="flex items-center gap-2">
                    <span className="w-1.5 h-1.5 rounded-full bg-amber-600" />
                    <span>{t('home.traceB2')}</span>
                  </div>
                  <div className="flex items-center gap-2">
                    <span className="w-1.5 h-1.5 rounded-full bg-amber-600" />
                    <span>{t('home.traceB3')}</span>
                  </div>
                </div>
              </div>

              <Link
                href="/trace"
                className="mt-6 inline-flex items-center justify-center gap-2 w-full py-2.5 px-4 rounded-xl bg-amber-600 hover:bg-amber-700 text-white font-bold text-xs transition shadow-2xs"
              >
                <span>{t('home.traceBtn')}</span>
                <ArrowRight className="w-3.5 h-3.5" />
              </Link>
            </div>

            {/* Card 4: Admin */}
            <div className="bg-white rounded-3xl border border-slate-200 p-6 flex flex-col justify-between shadow-xs hover:border-slate-800 hover:shadow-md transition group">
              <div className="space-y-4">
                <div className="flex items-center justify-between">
                  <div className="w-12 h-12 rounded-2xl bg-slate-100 text-slate-800 flex items-center justify-center border border-slate-200 group-hover:bg-slate-900 group-hover:text-white transition">
                    <ShieldCheck className="w-6 h-6" />
                  </div>
                  <span className="text-3xs uppercase tracking-wider font-bold px-2 py-0.5 rounded-full bg-slate-100 text-slate-700 border border-slate-200">
                    {t('home.adminTag')}
                  </span>
                </div>

                <div>
                  <h3 className="text-base font-extrabold text-slate-900 tracking-tight">
                    {t('home.adminTitle')}
                  </h3>
                  <p className="text-xs text-slate-600 mt-2 leading-relaxed">
                    {t('home.adminDesc')}
                  </p>
                </div>

                <div className="pt-2 border-t border-slate-100 space-y-1.5 text-xs text-slate-600">
                  <div className="flex items-center gap-2">
                    <span className="w-1.5 h-1.5 rounded-full bg-slate-800" />
                    <span>{t('home.adminB1')}</span>
                  </div>
                  <div className="flex items-center gap-2">
                    <span className="w-1.5 h-1.5 rounded-full bg-slate-800" />
                    <span>{t('home.adminB2')}</span>
                  </div>
                  <div className="flex items-center gap-2">
                    <span className="w-1.5 h-1.5 rounded-full bg-slate-800" />
                    <span>{t('home.adminB3')}</span>
                  </div>
                </div>
              </div>

              <Link
                href="/admin"
                className="mt-6 inline-flex items-center justify-center gap-2 w-full py-2.5 px-4 rounded-xl bg-slate-900 hover:bg-slate-800 text-white font-bold text-xs transition shadow-2xs"
              >
                <span>{t('home.adminBtn')}</span>
                <ArrowRight className="w-3.5 h-3.5" />
              </Link>
            </div>
          </div>

          {/* Android Notice */}
          <div className="mt-8 bg-slate-900 text-white rounded-3xl p-6 sm:p-8 border border-slate-800 flex flex-col md:flex-row items-center justify-between gap-6 shadow-sm">
            <div className="space-y-2 max-w-2xl">
              <div className="inline-flex items-center gap-2 px-2.5 py-0.5 rounded-md text-2xs font-bold uppercase tracking-wider bg-emerald-500/20 text-emerald-300 border border-emerald-500/30">
                <Smartphone className="w-3 h-3 text-emerald-400" />
                {t('home.mobileBadge')}
              </div>
              <h3 className="text-lg font-bold text-white">
                {t('home.mobileTitle')}
              </h3>
              <p className="text-xs sm:text-sm text-slate-300 leading-relaxed">
                {t('home.mobileDesc')}
              </p>
            </div>
            <div className="shrink-0 flex flex-wrap gap-2">
              <span className="px-3 py-1.5 rounded-xl bg-slate-800 text-slate-200 text-xs font-mono border border-slate-700">Kotlin &amp; Compose</span>
              <span className="px-3 py-1.5 rounded-xl bg-slate-800 text-slate-200 text-xs font-mono border border-slate-700">Room SQLite</span>
              <span className="px-3 py-1.5 rounded-xl bg-slate-800 text-slate-200 text-xs font-mono border border-slate-700">GPS Geo-Tagging</span>
            </div>
          </div>
        </section>

        {/* 4. How It Works */}
        <section id="how-it-works" className="bg-slate-100/70 border-y border-slate-200/80 py-16 sm:py-20">
          <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
            <div className="text-center max-w-2xl mx-auto mb-14">
              <div className="inline-flex items-center gap-1.5 px-3 py-1 rounded-full text-xs font-semibold bg-emerald-50 text-emerald-800 border border-emerald-200 mb-3">
                {t('home.howBadge')}
              </div>
              <h2 className="text-2xl sm:text-3xl font-extrabold text-slate-900 tracking-tight">
                {t('home.howTitle')}
              </h2>
              <p className="mt-2 text-sm text-slate-600">
                {t('home.howSubtitle')}
              </p>
            </div>

            <div className="grid grid-cols-1 md:grid-cols-5 gap-6 relative">
              {[
                { num: '01', Icon: Sprout, title: t('home.step1Title'), desc: t('home.step1Desc'), footer: t('home.step1Footer') },
                { num: '02', Icon: CheckCircle2, title: t('home.step2Title'), desc: t('home.step2Desc'), footer: t('home.step2Footer') },
                { num: '03', Icon: Layers, title: t('home.step3Title'), desc: t('home.step3Desc'), footer: t('home.step3Footer') },
                { num: '04', Icon: Truck, title: t('home.step4Title'), desc: t('home.step4Desc'), footer: t('home.step4Footer') },
                { num: '05', Icon: QrCode, title: t('home.step5Title'), desc: t('home.step5Desc'), footer: t('home.step5Footer') },
              ].map(({ num, Icon, title, desc, footer }) => (
                <div key={num} className="bg-white rounded-2xl p-5 border border-slate-200/80 shadow-xs flex flex-col justify-between relative group hover:border-emerald-600 transition">
                  <div className="space-y-3">
                    <div className="flex items-center justify-between">
                      <span className="text-xs font-extrabold text-emerald-700 font-mono bg-emerald-50 px-2 py-0.5 rounded border border-emerald-100">
                        STEP {num}
                      </span>
                      <Icon className="w-5 h-5 text-emerald-600" />
                    </div>
                    <h4 className="text-sm font-bold text-slate-900">{title}</h4>
                    <p className="text-xs text-slate-600 leading-relaxed">{desc}</p>
                  </div>
                  <div className="mt-4 pt-3 border-t border-slate-100 text-3xs font-medium text-slate-400">
                    {footer}
                  </div>
                </div>
              ))}
            </div>
          </div>
        </section>

        {/* 5. About Section */}
        <section id="about" className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-20">
          <div className="max-w-3xl mx-auto text-center space-y-4 mb-12">
            <div className="inline-flex items-center gap-1.5 px-3 py-1 rounded-full text-xs font-semibold bg-emerald-50 text-emerald-800 border border-emerald-200">
              {t('home.aboutBadge')}
            </div>
            <h2 className="text-2xl sm:text-3xl font-extrabold text-slate-900 tracking-tight leading-tight">
              {t('home.aboutTitle')}
            </h2>
            <p className="text-sm text-slate-600 leading-relaxed">
              {t('home.aboutSubtitle')}
            </p>
          </div>

          <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-6">
            <div className="p-6 rounded-3xl bg-white border border-slate-200 shadow-xs space-y-3">
              <div className="w-10 h-10 rounded-xl bg-emerald-50 text-emerald-700 flex items-center justify-center font-bold">
                <Shield className="w-5 h-5" />
              </div>
              <h4 className="text-sm font-bold text-slate-900">{t('home.pillar1Title')}</h4>
              <p className="text-xs text-slate-600 leading-relaxed">{t('home.pillar1Desc')}</p>
            </div>

            <div className="p-6 rounded-3xl bg-white border border-slate-200 shadow-xs space-y-3">
              <div className="w-10 h-10 rounded-xl bg-blue-50 text-blue-700 flex items-center justify-center font-bold">
                <FileCheck className="w-5 h-5" />
              </div>
              <h4 className="text-sm font-bold text-slate-900">{t('home.pillar2Title')}</h4>
              <p className="text-xs text-slate-600 leading-relaxed">{t('home.pillar2Desc')}</p>
            </div>

            <div className="p-6 rounded-3xl bg-white border border-slate-200 shadow-xs space-y-3">
              <div className="w-10 h-10 rounded-xl bg-amber-50 text-amber-700 flex items-center justify-center font-bold">
                <Database className="w-5 h-5" />
              </div>
              <h4 className="text-sm font-bold text-slate-900">{t('home.pillar3Title')}</h4>
              <p className="text-xs text-slate-600 leading-relaxed">{t('home.pillar3Desc')}</p>
            </div>

            <div className="p-6 rounded-3xl bg-white border border-slate-200 shadow-xs space-y-3">
              <div className="w-10 h-10 rounded-xl bg-purple-50 text-purple-700 flex items-center justify-center font-bold">
                <Lock className="w-5 h-5" />
              </div>
              <h4 className="text-sm font-bold text-slate-900">{t('home.pillar4Title')}</h4>
              <p className="text-xs text-slate-600 leading-relaxed">{t('home.pillar4Desc')}</p>
            </div>
          </div>
        </section>
      </main>

      {/* 6. Footer */}
      <footer className="bg-slate-950 text-slate-400 text-xs border-t border-slate-800">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-12">
          <div className="grid grid-cols-1 md:grid-cols-4 gap-8">
            <div className="md:col-span-2 space-y-3">
              <div className="flex items-center space-x-2.5">
                <div className="w-8 h-8 rounded-xl bg-emerald-600 flex items-center justify-center font-bold text-white text-xs">
                  <Sprout className="w-4 h-4" />
                </div>
                <div className="text-white font-bold text-base">
                  {t('common.brandBilingual')}
                </div>
              </div>
              <p className="text-xs text-slate-400 leading-relaxed max-w-md">
                {t('home.footerDesc')}
              </p>
              <div className="text-3xs text-slate-500 pt-2 font-mono">
                System Build: v1.0.0 • Python FastAPI &amp; Next.js Enterprise Stack
              </div>
            </div>

            <div>
              <div className="text-xs font-bold uppercase tracking-wider text-white mb-3">
                {t('home.footerPortals')}
              </div>
              <ul className="space-y-2 text-xs">
                <li>
                  <Link href="/fpo" className="hover:text-emerald-400 transition">
                    {t('home.footerFpo')}
                  </Link>
                </li>
                <li>
                  <Link href="/buyer" className="hover:text-emerald-400 transition">
                    {t('home.footerBuyer')}
                  </Link>
                </li>
                <li>
                  <Link href="/admin" className="hover:text-emerald-400 transition">
                    {t('home.footerAdmin')}
                  </Link>
                </li>
                <li>
                  <Link href="/trace" className="hover:text-emerald-400 transition">
                    {t('home.footerTrace')}
                  </Link>
                </li>
              </ul>
            </div>

            <div>
              <div className="text-xs font-bold uppercase tracking-wider text-white mb-3">
                {t('home.footerPublicTrace')}
              </div>
              <p className="text-2xs text-slate-400 leading-relaxed mb-3">
                {t('home.footerTraceDesc')}
              </p>
              <Link
                href="/trace/soya-baramati-2026-demo"
                className="inline-flex items-center gap-1.5 px-3 py-1.5 rounded-lg bg-emerald-900/60 hover:bg-emerald-800 text-emerald-300 border border-emerald-700/50 text-2xs font-semibold transition"
              >
                <span>{t('home.footerDemoBtn')}</span>
                <ExternalLink className="w-3 h-3" />
              </Link>
            </div>
          </div>

          <div className="mt-12 pt-6 border-t border-slate-800/80 flex flex-col sm:flex-row items-center justify-between gap-4 text-3xs text-slate-500">
            <p>{t('home.footerCopyright')}</p>
            <p className="font-mono">
              Offline-First Mobile Architecture • SHA-256 Merkle Provenance
            </p>
          </div>
        </div>
      </footer>
    </div>
  );
}
