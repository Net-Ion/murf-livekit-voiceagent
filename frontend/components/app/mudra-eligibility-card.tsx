'use client';

import React, { useState } from 'react';
import {
  Landmark,
  CheckCircle2,
  XCircle,
  FileText,
  Clock,
  ShieldCheck,
  ChevronDown,
  ChevronUp,
} from 'lucide-react';

export interface MudraEligibilityData {
  scheme?: string;
  scheme_hindi?: string;
  category?: string;
  eligibility_status?: string;
  max_loan_limit?: number;
  requested_amount?: number;
  business_type?: string;
  reason?: string;
  document_checklist?: string[];
  data_source?: string;
  checked_at?: string;
}

interface MudraEligibilityCardProps {
  data?: MudraEligibilityData;
  className?: string;
}

export function MudraEligibilityCard({ data, className = '' }: MudraEligibilityCardProps) {
  const [expanded, setExpanded] = useState(true);

  // Default demonstration state if data is loading or initial
  const scheme = data?.scheme || 'Pradhan Mantri Mudra Yojana (PMMY)';
  const schemeHindi = data?.scheme_hindi || 'प्रधानमंत्री मुद्रा योजना';
  const category = data?.category || 'Shishu';
  const status = data?.eligibility_status || 'Eligible';
  const documents = data?.document_checklist || [
    'Aadhaar Card / Voter ID (Identity Proof)',
    'PAN Card / Form 60',
    'Proof of Business Location / Residence Utility Bill',
    '2 Passport Size Photographs',
    'Quotation / Invoice for Machinery or Equipment',
  ];
  const checkedAt = data?.checked_at
    ? new Date(data.checked_at).toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' })
    : new Date().toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' });
  const dataSource = data?.data_source || 'Local Mudra Rule Engine v1.0';

  const isEligible = status.toLowerCase() === 'eligible';

  return (
    <div
      className={`w-full max-w-lg bg-white/80 dark:bg-slate-900/90 backdrop-blur-xl border border-blue-100/60 dark:border-blue-900/40 rounded-3xl p-5 md:p-6 shadow-xl transition-all duration-300 ${className}`}
    >
      {/* Header */}
      <div className="flex items-start justify-between gap-3 mb-4">
        <div className="flex items-center gap-3">
          <div className="bg-gradient-to-tr from-blue-600 to-sky-500 text-white p-3 rounded-2xl shadow-md shadow-blue-500/20">
            <Landmark className="size-6" />
          </div>
          <div>
            <h3 className="font-extrabold text-base md:text-lg text-blue-950 dark:text-blue-50 leading-snug">
              {scheme}
            </h3>
            <p className="text-xs text-blue-600 dark:text-blue-400 font-bold">
              {schemeHindi}
            </p>
          </div>
        </div>

        {/* Status Pill */}
        <div
          className={`inline-flex items-center gap-1.5 px-3 py-1 rounded-full text-xs font-extrabold tracking-wide uppercase shadow-xs ${
            isEligible
              ? 'bg-emerald-100/80 dark:bg-emerald-950/60 text-emerald-800 dark:text-emerald-300 border border-emerald-300/40'
              : 'bg-amber-100/80 dark:bg-amber-950/60 text-amber-800 dark:text-amber-300 border border-amber-300/40'
          }`}
        >
          {isEligible ? (
            <CheckCircle2 className="size-3.5 text-emerald-600 dark:text-emerald-400" />
          ) : (
            <XCircle className="size-3.5 text-amber-600 dark:text-amber-400" />
          )}
          <span>{status}</span>
        </div>
      </div>

      {/* Grid Specs */}
      <div className="grid grid-cols-2 gap-3 mb-4">
        {/* Category Pill */}
        <div className="bg-blue-50/70 dark:bg-slate-800/60 border border-blue-100/40 dark:border-slate-800 p-3 rounded-2xl">
          <span className="text-[10px] text-blue-800/60 dark:text-blue-300/60 font-bold uppercase tracking-wider block mb-1">
            Category / श्रेणी
          </span>
          <span className="text-sm font-extrabold text-blue-950 dark:text-blue-100 flex items-center gap-1.5">
            <ShieldCheck className="size-4 text-blue-600 dark:text-blue-400" />
            {category}
          </span>
        </div>

        {/* Max Loan Limit Pill */}
        <div className="bg-blue-50/70 dark:bg-slate-800/60 border border-blue-100/40 dark:border-slate-800 p-3 rounded-2xl">
          <span className="text-[10px] text-blue-800/60 dark:text-blue-300/60 font-bold uppercase tracking-wider block mb-1">
            Loan Limit / ऋण सीमा
          </span>
          <span className="text-sm font-extrabold text-emerald-700 dark:text-emerald-400">
            {category === 'Shishu'
              ? 'Up to ₹50,000'
              : category === 'Kishor'
              ? '₹50,001 - ₹5 Lakhs'
              : category === 'Tarun'
              ? '₹5 Lakhs - ₹10 Lakhs'
              : 'Not Covered (> ₹10L)'}
          </span>
        </div>
      </div>

      {/* Documents Collapsible Checklist */}
      <div className="border-t border-blue-100/30 dark:border-blue-900/30 pt-3">
        <button
          onClick={() => setExpanded(!expanded)}
          className="w-full flex items-center justify-between text-xs font-bold text-blue-900 dark:text-blue-200 py-1 cursor-pointer hover:text-blue-600 transition-colors"
        >
          <div className="flex items-center gap-2">
            <FileText className="size-4 text-blue-600 dark:text-blue-400" />
            <span>Required Documents ({documents.length}) / आवश्यक दस्तावेज</span>
          </div>
          {expanded ? (
            <ChevronUp className="size-4 text-blue-500" />
          ) : (
            <ChevronDown className="size-4 text-blue-500" />
          )}
        </button>

        {expanded && (
          <ul className="mt-2 space-y-1.5 text-xs text-blue-900/80 dark:text-blue-200/80 bg-white/40 dark:bg-slate-950/40 p-3 rounded-2xl border border-blue-50 dark:border-slate-800">
            {documents.map((doc, idx) => (
              <li key={idx} className="flex items-start gap-2 leading-relaxed">
                <span className="text-blue-600 dark:text-blue-400 font-bold mt-0.5">•</span>
                <span>{doc}</span>
              </li>
            ))}
          </ul>
        )}
      </div>

      {/* Footer Timestamp */}
      <div className="mt-4 pt-3 border-t border-blue-100/20 dark:border-blue-900/20 flex items-center justify-between text-[11px] text-blue-800/60 dark:text-blue-300/60 font-medium">
        <div className="flex items-center gap-1.5">
          <Clock className="size-3.5 text-blue-500" />
          <span>Last Checked: {checkedAt}</span>
        </div>
        <span className="bg-blue-100/40 dark:bg-blue-950/40 border border-blue-200/30 px-2 py-0.5 rounded-full text-[10px] font-bold">
          {dataSource}
        </span>
      </div>
    </div>
  );
}
