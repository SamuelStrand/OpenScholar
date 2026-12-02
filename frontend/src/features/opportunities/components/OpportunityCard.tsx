import {
  ArrowUpRight,
  BadgeCheck,
  BookOpen,
  BriefcaseBusiness,
  CalendarDays,
  Compass,
  GraduationCap,
  MapPin,
  Medal,
  Sun,
} from 'lucide-react'
import type { ReactNode } from 'react'
import { Link } from 'react-router'
import type { Opportunity } from '../types'
import {
  categoryLabels,
  deadlineLabel,
  educationLabels,
  fundingLabels,
} from '../utils/presentation'

const categoryIcons = {
  scholarship: GraduationCap,
  grant: BookOpen,
  internship: BriefcaseBusiness,
  exchange: Compass,
  fellowship: Medal,
  summer_school: Sun,
}

export function OpportunityBadges({ item }: { item: Opportunity }) {
  return (
    <span className="badges">
      <span className="tag category-tag">{categoryLabels[item.category]}</span>
      {item.is_demo && <span className="tag demo-tag">Demo</span>}
      {item.verification_status === 'verified' && (
        <span className="tag verified-tag">
          <BadgeCheck size={15} aria-hidden="true" />
          Verified
        </span>
      )}
      {!item.is_demo && item.verification_status === 'unverified' && (
        <span className="tag">Unverified</span>
      )}
    </span>
  )
}

export function OpportunityCard({
  item,
  catalogUrl,
  action,
}: {
  item: Opportunity
  catalogUrl: string
  action?: ReactNode
}) {
  const Icon = categoryIcons[item.category]
  return (
    <article className="opportunity-card">
      <div className="card-top">
        <span className="category-icon">
          <Icon size={19} aria-hidden="true" />
        </span>
        <OpportunityBadges item={item} />
        {action && <span className="card-action">{action}</span>}
      </div>
      <div>
        <h3>
          <Link to={`/opportunities/${item.slug}`} state={{ catalogUrl }}>
            {item.title}
            <ArrowUpRight size={18} aria-hidden="true" />
          </Link>
        </h3>
        <p className="organization">{item.organization}</p>
      </div>
      <div className="card-meta">
        <span>
          <MapPin size={15} aria-hidden="true" />
          {item.country}
        </span>
        <span>
          <GraduationCap size={16} aria-hidden="true" />
          {educationLabels[item.education_level]}
        </span>
      </div>
      <div className="card-bottom">
        <span>{fundingLabels[item.funding_type]}</span>
        <span>
          <CalendarDays size={15} aria-hidden="true" />
          {deadlineLabel(item.deadline_status, item.deadline)}
        </span>
      </div>
    </article>
  )
}
