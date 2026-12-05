import type { Component } from 'vue'
import { Award, BookOpenText, Gauge, GitBranch, House, Info, ShieldCheck, Sparkles, UserRound } from 'lucide-vue-next'

export interface NavLink {
  to: string
  label: string
  icon: Component
}

/** Single source of truth for the primary navigation used by the sidebar and mobile menu. */
export const navLinks: NavLink[] = [
  { to: '/', label: 'Home', icon: House },
  { to: '/explore', label: 'Explore', icon: GitBranch },
  { to: '/techniques', label: 'Techniques', icon: BookOpenText },
  { to: '/dashboard', label: 'Dashboard', icon: Gauge },
  { to: '/belts', label: 'Belts', icon: Award },
  { to: '/positions', label: 'Positions', icon: Sparkles },
  { to: '/contribute', label: 'Contribute', icon: UserRound },
  { to: '/moderation', label: 'Review', icon: ShieldCheck },
]

/** Secondary, lower-frequency destinations kept separate from the primary rail. */
export const secondaryNavLinks: NavLink[] = [
  { to: '/about', label: 'About RollSense', icon: Info },
]

export const isNavActive = (routePath: string, path: string) =>
  routePath === path || routePath.startsWith(`${path}/`)
