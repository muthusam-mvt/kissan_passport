'use client';

import React, { useState, useEffect } from 'react';
import { Navbar } from '@/components/ui/Navbar';
import { StatCard } from '@/components/ui/StatCard';
import { Badge, StatusBadge } from '@/components/ui/Badge';
import { Toast, ToastMessage } from '@/components/ui/Toast';
import { AuthCard } from '@/components/ui/AuthCard';
import { formatINR, formatQuantity, formatDateTime } from '@/lib/utils';
import { useTranslation } from '@/lib/i18n';

const API_BASE = process.env.NEXT_PUBLIC_API_URL || 'http://localhost:8001/api/v1';

interface AdminStats {
  total_users: number;
  total_farmers: number;
  total_farms: number;
  total_acres: number;
  total_harvest_quantity_quintals: number;
  total_batches_created: number;
  total_purchase_orders: number;
  total_transacted_inr: number;
  total_settled_inr: number;
  total_fpos: number;
}

interface UserRecord {
  id: number;
  phone_number: string;
  full_name: string;
  role: string;
  is_active: boolean;
  organization_name: string | null;
  created_at: string;
}

interface Organization {
  id: number;
  name: string;
  code: string;
  type: string;
  state: string;
  district: string;
  contact_person: string;
  phone: string;
  is_active: boolean;
}

interface AuditLog {
  id: number;
  user_id: number | null;
  user_name: string | null;
  action: string;
  entity_type: string;
  entity_id: string | null;
  details: string | null;
  ip_address: string | null;
  created_at: string;
}

export default function AdminPortal() {
  const { t } = useTranslation();
  const [token, setToken] = useState<string | null>(null);
  const [currentUser, setCurrentUser] = useState<{ full_name: string; role: string } | null>(null);
  const [activeTab, setActiveTab] = useState<'stats' | 'users' | 'organizations' | 'audit'>('stats');

  const [stats, setStats] = useState<AdminStats | null>(null);
  const [users, setUsers] = useState<UserRecord[]>([]);
  const [orgs, setOrgs] = useState<Organization[]>([]);
  const [auditLogs, setAuditLogs] = useState<AuditLog[]>([]);
  const [auditSearch, setAuditSearch] = useState('');
  const [userRoleFilter, setUserRoleFilter] = useState<string>('ALL');

  const [loading, setLoading] = useState(false);
  const [authError, setAuthError] = useState<string | null>(null);
  const [toast, setToast] = useState<ToastMessage | null>(null);

  useEffect(() => {
    const savedToken = typeof window !== 'undefined' ? localStorage.getItem('kp_admin_token') || localStorage.getItem('kp_token') : null;
    const savedRole = typeof window !== 'undefined' ? localStorage.getItem('kp_role') : null;
    if (savedToken && savedRole === 'ADMIN') {
      setToken(savedToken);
      setCurrentUser({ full_name: localStorage.getItem('kp_user_name') || 'Kisan Administrator', role: 'ADMIN' });
      loadAdminData(savedToken);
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
        if (data.role !== 'ADMIN') {
          setAuthError(t('auth.accessDeniedAdmin'));
          return;
        }
        setToken(data.access_token);
        setCurrentUser({ full_name: data.full_name || 'Kisan Admin', role: data.role });
        localStorage.setItem('kp_token', data.access_token);
        localStorage.setItem('kp_admin_token', data.access_token);
        localStorage.setItem('kp_role', data.role);
        localStorage.setItem('kp_user_name', data.full_name || 'Kisan Admin');
        await loadAdminData(data.access_token);
        setToast({ type: 'success', text: t('admin.loginSuccess') });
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
    localStorage.removeItem('kp_admin_token');
    localStorage.removeItem('kp_role');
    localStorage.removeItem('kp_user_name');
    setToken(null);
    setCurrentUser(null);
    setStats(null);
    setUsers([]);
    setOrgs([]);
    setAuditLogs([]);
  }

  async function loadAdminData(authToken: string) {
    setLoading(true);
    try {
      const headers = { Authorization: `Bearer ${authToken}` };

      const [statsRes, usersRes, orgsRes, auditRes] = await Promise.all([
        fetch(`${API_BASE}/admin/stats`, { headers }).then((r) => (r.ok ? r.json() : null)),
        fetch(`${API_BASE}/admin/users`, { headers }).then((r) => (r.ok ? r.json() : [])),
        fetch(`${API_BASE}/organizations/`, { headers }).then((r) => (r.ok ? r.json() : [])),
        fetch(`${API_BASE}/admin/audit-logs`, { headers }).then((r) => (r.ok ? r.json() : [])),
      ]);

      if (statsRes) setStats(statsRes);
      if (Array.isArray(usersRes)) setUsers(usersRes);
      if (Array.isArray(orgsRes)) setOrgs(orgsRes);
      if (Array.isArray(auditRes)) setAuditLogs(auditRes);
    } catch (err: any) {
      setToast({ type: 'error', text: err.message || 'Error loading administration data' });
    } finally {
      setLoading(false);
    }
  }

  async function toggleUserActive(userId: number, currentStatus: boolean) {
    if (!token) return;
    try {
      const res = await fetch(`${API_BASE}/admin/users/${userId}/toggle-active`, {
        method: 'PUT',
        headers: { Authorization: `Bearer ${token}` },
      });
      if (res.ok) {
        setUsers((prev) =>
          prev.map((u) => (u.id === userId ? { ...u, is_active: !currentStatus } : u))
        );
        setToast({
          type: 'success',
          text: `#${userId} → ${!currentStatus ? t('status.ACTIVE') : t('status.INACTIVE')}`,
        });
      }
    } catch (err: any) {
      setToast({ type: 'error', text: err.message });
    }
  }

  const filteredUsers = users.filter((u) =>
    userRoleFilter === 'ALL' ? true : u.role.toUpperCase() === userRoleFilter
  );

  const filteredAudits = auditLogs.filter((a) => {
    if (!auditSearch.trim()) return true;
    const q = auditSearch.toLowerCase();
    return (
      a.action.toLowerCase().includes(q) ||
      a.entity_type.toLowerCase().includes(q) ||
      (a.entity_id && a.entity_id.toLowerCase().includes(q)) ||
      (a.user_name && a.user_name.toLowerCase().includes(q)) ||
      (a.details && a.details.toLowerCase().includes(q))
    );
  });

  if (!token) {
    return (
      <AuthCard
        title={t('admin.loginTitle')}
        subtitle={t('admin.loginSubtitle')}
        roleBadgeText={t('admin.roleBadge')}
        roleIconText="KP"
        accent="slate"
        demoCredentials={{ phone: '9876543000', pass: 'Password@123', label: t('admin.demoLabel') }}
        onSubmit={handleLogin}
        error={authError}
        loading={loading}
      />
    );
  }

  return (
    <div className="min-h-screen bg-slate-50 flex flex-col">
      <Navbar
        portalName={t('admin.portalName')}
        portalSubtitle={t('admin.portalSubtitle')}
        portalBadge="AD"
        userFullName={currentUser?.full_name}
        userRole={t('admin.roleLabel')}
        onLogout={handleLogout}
        headerColorClass="bg-slate-900"
      />

      <div className="bg-white border-b border-slate-200">
        <div className="max-w-7xl mx-auto px-6 flex items-center justify-between">
          <div className="flex space-x-8 overflow-x-auto no-scrollbar">
            {[
              { id: 'stats', label: t('admin.tabStats') },
              { id: 'users', label: t('admin.tabUsers', { count: users.length }) },
              { id: 'organizations', label: t('admin.tabOrgs', { count: orgs.length }) },
              { id: 'audit', label: t('admin.tabAudit', { count: auditLogs.length }) },
            ].map((tab) => (
              <button
                key={tab.id}
                onClick={() => {
                  setActiveTab(tab.id as any);
                  setToast(null);
                }}
                className={`py-4 text-sm font-semibold border-b-2 transition whitespace-nowrap ${
                  activeTab === tab.id
                    ? 'border-emerald-600 text-slate-900 font-bold'
                    : 'border-transparent text-slate-500 hover:text-slate-800'
                }`}
              >
                {tab.label}
              </button>
            ))}
          </div>

          <button
            onClick={() => token && loadAdminData(token)}
            disabled={loading}
            className="hidden sm:inline-flex items-center text-xs text-slate-600 hover:text-slate-900 border border-slate-200 px-3 py-1.5 rounded-lg hover:bg-slate-50 transition font-medium"
          >
            {loading ? t('common.refreshing') : t('common.refresh')}
          </button>
        </div>
      </div>

      <main className="max-w-7xl mx-auto px-6 py-8 flex-1 w-full space-y-6">
        <Toast message={toast} onClose={() => setToast(null)} />

        {activeTab === 'stats' && (
          <div className="space-y-6 animate-in fade-in duration-150">
            <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-5 gap-4">
              <StatCard
                label={t('admin.kpiFarmers')}
                value={`${stats?.total_farmers ?? 0}`}
                subtext={t('admin.kpiAcres', { acres: stats?.total_acres ?? 0 })}
                accent="slate"
                badge={t('common.active')}
              />
              <StatCard
                label={t('admin.kpiHarvests')}
                value={formatQuantity(stats?.total_harvest_quantity_quintals ?? 0, t('common.qtl'))}
                subtext={t('admin.kpiPlots', { count: stats?.total_farms ?? 0 })}
                accent="emerald"
              />
              <StatCard
                label={t('admin.kpiBatches')}
                value={`${stats?.total_batches_created ?? 0}`}
                subtext={t('home.statBatchesSub')}
                accent="blue"
              />
              <StatCard
                label={t('admin.kpiOrders')}
                value={`${stats?.total_purchase_orders ?? 0}`}
                subtext={t('admin.kpiOrdersSub')}
                accent="blue"
              />
              <StatCard
                label={t('admin.kpiReconciled')}
                value={formatINR(stats?.total_settled_inr ?? 0)}
                subtext={t('admin.kpiTransacted', { amount: formatINR(stats?.total_transacted_inr ?? 0) })}
                accent="purple"
                badge={t('status.RECONCILED')}
              />
            </div>

            <div className="bg-slate-900 text-white rounded-3xl p-6 sm:p-8 shadow-sm">
              <div className="flex items-center gap-2 mb-2">
                <span className="w-2.5 h-2.5 rounded-full bg-emerald-400 animate-pulse"></span>
                <span className="text-3xs uppercase tracking-widest font-extrabold text-emerald-400">
                  {t('admin.govBadge')}
                </span>
              </div>
              <h3 className="text-xl sm:text-2xl font-extrabold tracking-tight">{t('admin.govTitle')}</h3>
              <p className="text-xs sm:text-sm text-slate-300 mt-2 max-w-3xl leading-relaxed">{t('admin.govDesc')}</p>

              <div className="grid grid-cols-1 md:grid-cols-3 gap-4 mt-6 pt-6 border-t border-slate-800 text-xs">
                <div className="bg-slate-800/80 rounded-2xl p-4 border border-slate-700/60">
                  <p className="font-bold text-white text-sm">{t('admin.govCard1Title')}</p>
                  <p className="text-slate-400 mt-1">{t('admin.govCard1Desc')}</p>
                </div>
                <div className="bg-slate-800/80 rounded-2xl p-4 border border-slate-700/60">
                  <p className="font-bold text-white text-sm">{t('admin.govCard2Title')}</p>
                  <p className="text-slate-400 mt-1">{t('admin.govCard2Desc')}</p>
                </div>
                <div className="bg-slate-800/80 rounded-2xl p-4 border border-slate-700/60">
                  <p className="font-bold text-white text-sm">{t('admin.govCard3Title')}</p>
                  <p className="text-slate-400 mt-1">{t('admin.govCard3Desc')}</p>
                </div>
              </div>
            </div>
          </div>
        )}

        {activeTab === 'users' && (
          <div className="bg-white rounded-3xl border border-slate-200 shadow-xs overflow-hidden animate-in fade-in duration-150">
            <div className="p-5 sm:p-6 border-b border-slate-100 flex flex-col sm:flex-row justify-between items-start sm:items-center gap-4 bg-slate-50/50">
              <div>
                <h3 className="font-extrabold text-base sm:text-lg text-slate-900">{t('admin.usersTitle')}</h3>
                <p className="text-xs text-slate-500 mt-0.5">{t('admin.usersDesc')}</p>
              </div>

              <div className="flex items-center gap-1.5 bg-slate-100 p-1 rounded-xl text-xs font-semibold">
                {['ALL', 'FARMER', 'FPO', 'BUYER', 'ADMIN'].map((r) => (
                  <button
                    key={r}
                    onClick={() => setUserRoleFilter(r)}
                    className={`px-3 py-1 rounded-lg transition ${
                      userRoleFilter === r
                        ? 'bg-white text-slate-900 shadow-2xs font-bold'
                        : 'text-slate-600 hover:text-slate-900'
                    }`}
                  >
                    {r}
                  </button>
                ))}
              </div>
            </div>

            <div className="overflow-x-auto">
              <table className="w-full text-left text-sm text-slate-600">
                <thead className="bg-slate-50 text-3xs font-bold uppercase tracking-wider text-slate-500 border-b border-slate-100">
                  <tr>
                    <th className="px-6 py-3.5">{t('admin.colId')}</th>
                    <th className="px-6 py-3.5">{t('admin.colName')}</th>
                    <th className="px-6 py-3.5">{t('admin.colMobile')}</th>
                    <th className="px-6 py-3.5">{t('admin.colRole')}</th>
                    <th className="px-6 py-3.5">{t('admin.colOrg')}</th>
                    <th className="px-6 py-3.5">{t('admin.colStatus')}</th>
                    <th className="px-6 py-3.5 text-right">{t('admin.colAccess')}</th>
                  </tr>
                </thead>
                <tbody className="divide-y divide-slate-100 text-xs">
                  {filteredUsers.map((u) => (
                    <tr key={u.id} className="hover:bg-slate-50/80 transition-colors">
                      <td className="px-6 py-4 font-mono font-medium text-slate-500">#{u.id}</td>
                      <td className="px-6 py-4 font-bold text-slate-900">{u.full_name}</td>
                      <td className="px-6 py-4 font-mono text-slate-700">{u.phone_number}</td>
                      <td className="px-6 py-4">
                        <Badge
                          variant={
                            u.role === 'ADMIN'
                              ? 'purple'
                              : u.role === 'FPO'
                              ? 'success'
                              : u.role === 'BUYER'
                              ? 'info'
                              : 'default'
                          }
                        >
                          {u.role}
                        </Badge>
                      </td>
                      <td className="px-6 py-4 text-slate-700 font-medium">{u.organization_name || '—'}</td>
                      <td className="px-6 py-4"><StatusBadge status={u.is_active ? 'ACTIVE' : 'INACTIVE'} /></td>
                      <td className="px-6 py-4 text-right">
                        <button
                          onClick={() => toggleUserActive(u.id, u.is_active)}
                          className={`px-3 py-1.5 rounded-xl text-3xs font-extrabold border transition ${
                            u.is_active
                              ? 'bg-rose-50 text-rose-700 border-rose-200 hover:bg-rose-100'
                              : 'bg-emerald-50 text-emerald-700 border-emerald-200 hover:bg-emerald-100'
                          }`}
                        >
                          {u.is_active ? t('admin.suspendBtn') : t('admin.reactivateBtn')}
                        </button>
                      </td>
                    </tr>
                  ))}
                  {filteredUsers.length === 0 && (
                    <tr>
                      <td colSpan={7} className="text-center py-12 text-slate-400">{t('admin.noUsers')}</td>
                    </tr>
                  )}
                </tbody>
              </table>
            </div>
          </div>
        )}

        {activeTab === 'organizations' && (
          <div className="bg-white rounded-3xl border border-slate-200 shadow-xs overflow-hidden animate-in fade-in duration-150">
            <div className="p-5 sm:p-6 border-b border-slate-100 flex justify-between items-center bg-slate-50/50">
              <div>
                <h3 className="font-extrabold text-base sm:text-lg text-slate-900">{t('admin.orgsTitle')}</h3>
                <p className="text-xs text-slate-500 mt-0.5">{t('admin.orgsDesc')}</p>
              </div>
              <span className="text-xs font-bold text-slate-600 bg-slate-100 px-3 py-1 rounded-full">{orgs.length}</span>
            </div>

            <div className="overflow-x-auto">
              <table className="w-full text-left text-sm text-slate-600">
                <thead className="bg-slate-50 text-3xs font-bold uppercase tracking-wider text-slate-500 border-b border-slate-100">
                  <tr>
                    <th className="px-6 py-3.5">{t('admin.colCode')}</th>
                    <th className="px-6 py-3.5">{t('admin.colOrgName')}</th>
                    <th className="px-6 py-3.5">{t('admin.colType')}</th>
                    <th className="px-6 py-3.5">{t('admin.colLocation')}</th>
                    <th className="px-6 py-3.5">{t('admin.colContact')}</th>
                    <th className="px-6 py-3.5">{t('admin.colPhone')}</th>
                    <th className="px-6 py-3.5">{t('admin.colStatus')}</th>
                  </tr>
                </thead>
                <tbody className="divide-y divide-slate-100 text-xs">
                  {orgs.map((o) => (
                    <tr key={o.id} className="hover:bg-slate-50/80 transition-colors">
                      <td className="px-6 py-4 font-mono font-bold text-emerald-800 text-xs">{o.code}</td>
                      <td className="px-6 py-4 font-bold text-slate-900">{o.name}</td>
                      <td className="px-6 py-4">
                        <Badge variant={o.type === 'FPO' ? 'success' : 'info'}>{o.type || 'FPO'}</Badge>
                      </td>
                      <td className="px-6 py-4 font-medium text-slate-700">{o.district}, {o.state}</td>
                      <td className="px-6 py-4 font-medium text-slate-800">{o.contact_person}</td>
                      <td className="px-6 py-4 font-mono text-slate-600">{o.phone}</td>
                      <td className="px-6 py-4"><StatusBadge status={o.is_active ? 'ACTIVE' : 'INACTIVE'} /></td>
                    </tr>
                  ))}
                  {orgs.length === 0 && (
                    <tr>
                      <td colSpan={7} className="text-center py-12 text-slate-400">{t('admin.noOrgs')}</td>
                    </tr>
                  )}
                </tbody>
              </table>
            </div>
          </div>
        )}

        {activeTab === 'audit' && (
          <div className="bg-white rounded-3xl border border-slate-200 shadow-xs overflow-hidden animate-in fade-in duration-150">
            <div className="p-5 sm:p-6 border-b border-slate-100 flex flex-col sm:flex-row justify-between items-start sm:items-center gap-4 bg-slate-50/50">
              <div>
                <h3 className="font-extrabold text-base sm:text-lg text-slate-900">{t('admin.auditTitle')}</h3>
                <p className="text-xs text-slate-500 mt-0.5">{t('admin.auditDesc')}</p>
              </div>

              <div className="w-full sm:w-72">
                <input
                  type="text"
                  placeholder={t('admin.auditSearchPlaceholder')}
                  value={auditSearch}
                  onChange={(e) => setAuditSearch(e.target.value)}
                  className="w-full text-xs border border-slate-300 rounded-xl px-3.5 py-2 outline-none focus:ring-2 focus:ring-slate-500"
                />
              </div>
            </div>

            <div className="overflow-x-auto">
              <table className="w-full text-left text-sm text-slate-600">
                <thead className="bg-slate-50 text-3xs font-bold uppercase tracking-wider text-slate-500 border-b border-slate-100">
                  <tr>
                    <th className="px-6 py-3.5">{t('admin.colTimestamp')}</th>
                    <th className="px-6 py-3.5">{t('admin.colAction')}</th>
                    <th className="px-6 py-3.5">{t('admin.colEntity')}</th>
                    <th className="px-6 py-3.5">{t('admin.colEntityId')}</th>
                    <th className="px-6 py-3.5">{t('admin.colActor')}</th>
                    <th className="px-6 py-3.5">{t('admin.colPayload')}</th>
                  </tr>
                </thead>
                <tbody className="divide-y divide-slate-100 text-xs font-mono">
                  {filteredAudits.map((a) => (
                    <tr key={a.id} className="hover:bg-slate-50/80 transition-colors">
                      <td className="px-6 py-4 font-sans text-slate-500 text-3xs whitespace-nowrap">
                        {formatDateTime(a.created_at)}
                      </td>
                      <td className="px-6 py-4">
                        <Badge
                          variant={
                            a.action.includes('VERIFIED') || a.action.includes('RECONCILED')
                              ? 'success'
                              : a.action.includes('DISPATCH') || a.action.includes('CREATED')
                              ? 'info'
                              : 'default'
                          }
                        >
                          {a.action}
                        </Badge>
                      </td>
                      <td className="px-6 py-4 font-sans font-semibold text-slate-800">{a.entity_type}</td>
                      <td className="px-6 py-4 text-emerald-800 font-bold">{a.entity_id || '—'}</td>
                      <td className="px-6 py-4 font-sans text-slate-700 font-medium">
                        {a.user_name || (a.user_id ? `#${a.user_id}` : 'System')}
                      </td>
                      <td className="px-6 py-4 text-3xs text-slate-600 max-w-xs truncate" title={a.details || ''}>
                        {a.details || '—'}
                      </td>
                    </tr>
                  ))}
                  {filteredAudits.length === 0 && (
                    <tr>
                      <td colSpan={6} className="text-center py-12 text-slate-400 font-sans">{t('admin.noAudit')}</td>
                    </tr>
                  )}
                </tbody>
              </table>
            </div>
          </div>
        )}
      </main>
    </div>
  );
}
