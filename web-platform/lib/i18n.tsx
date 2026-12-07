'use client';

import React, { createContext, useContext, useState, useEffect, useCallback } from 'react';
import en from '@/locales/en.json';
import hi from '@/locales/hi.json';
import mr from '@/locales/mr.json';
import ta from '@/locales/ta.json';
import te from '@/locales/te.json';
import kn from '@/locales/kn.json';
import ml from '@/locales/ml.json';
import bn from '@/locales/bn.json';
import gu from '@/locales/gu.json';
import pa from '@/locales/pa.json';

export type LanguageCode = 'en' | 'hi' | 'mr' | 'ta' | 'te' | 'kn' | 'ml' | 'bn' | 'gu' | 'pa';

export interface LanguageOption {
  code: LanguageCode;
  name: string;
  nativeName: string;
  speechLocale: string;
}

export const SUPPORTED_LANGUAGES: LanguageOption[] = [
  { code: 'en', name: 'English', nativeName: 'English', speechLocale: 'en-IN' },
  { code: 'hi', name: 'Hindi', nativeName: 'हिन्दी (Hindi)', speechLocale: 'hi-IN' },
  { code: 'mr', name: 'Marathi', nativeName: 'मराठी (Marathi)', speechLocale: 'mr-IN' },
  { code: 'ta', name: 'Tamil', nativeName: 'தமிழ் (Tamil)', speechLocale: 'ta-IN' },
  { code: 'te', name: 'Telugu', nativeName: 'తెలుగు (Telugu)', speechLocale: 'te-IN' },
  { code: 'kn', name: 'Kannada', nativeName: 'ಕನ್ನಡ (Kannada)', speechLocale: 'kn-IN' },
  { code: 'ml', name: 'Malayalam', nativeName: 'മലയാളം (Malayalam)', speechLocale: 'ml-IN' },
  { code: 'bn', name: 'Bengali', nativeName: 'বাংলা (Bengali)', speechLocale: 'bn-IN' },
  { code: 'gu', name: 'Gujarati', nativeName: 'ગુજરાતી (Gujarati)', speechLocale: 'gu-IN' },
  { code: 'pa', name: 'Punjabi', nativeName: 'ਪੰਜਾਬੀ (Punjabi)', speechLocale: 'pa-IN' },
];

type TranslationDict = Record<string, Record<string, string>>;

const LOCALES: Record<LanguageCode, TranslationDict> = {
  en: en as TranslationDict,
  hi: hi as TranslationDict,
  mr: mr as TranslationDict,
  ta: ta as TranslationDict,
  te: te as TranslationDict,
  kn: kn as TranslationDict,
  ml: ml as TranslationDict,
  bn: bn as TranslationDict,
  gu: gu as TranslationDict,
  pa: pa as TranslationDict,
};

const STORAGE_KEY = 'kp_lang';

function isValidLang(val: string | null): val is LanguageCode {
  return !!val && val in LOCALES;
}

interface LanguageContextValue {
  language: LanguageCode;
  setLanguage: (lang: LanguageCode) => void;
  t: (key: string, vars?: Record<string, string | number>) => string;
}

const LanguageContext = createContext<LanguageContextValue>({
  language: 'en',
  setLanguage: () => {},
  t: (key: string) => key,
});

export function LanguageProvider({ children }: { children: React.ReactNode }) {
  const [language, setLanguageState] = useState<LanguageCode>('en');

  useEffect(() => {
    if (typeof window === 'undefined') return;
    const saved = localStorage.getItem(STORAGE_KEY);
    if (isValidLang(saved)) {
      setLanguageState(saved);
      document.documentElement.lang = saved;
    }
  }, []);

  const setLanguage = useCallback((lang: LanguageCode) => {
    if (!isValidLang(lang)) return;
    setLanguageState(lang);
    if (typeof window !== 'undefined') {
      localStorage.setItem(STORAGE_KEY, lang);
      document.documentElement.lang = lang;
    }
  }, []);

  const t = useCallback(
    (key: string, vars?: Record<string, string | number>): string => {
      const [section, subkey] = key.split('.');
      const activeDict = LOCALES[language] || LOCALES.en;
      const fallbackDict = LOCALES.en;

      let value =
        (section && subkey && activeDict?.[section]?.[subkey]) ||
        (section && subkey && fallbackDict?.[section]?.[subkey]) ||
        key;

      if (vars) {
        Object.entries(vars).forEach(([k, v]) => {
          value = value.replace(new RegExp(`\\{${k}\\}`, 'g'), String(v));
        });
      }
      return value;
    },
    [language]
  );

  return (
    <LanguageContext.Provider value={{ language, setLanguage, t }}>
      {children}
    </LanguageContext.Provider>
  );
}

export function useTranslation() {
  return useContext(LanguageContext);
}
