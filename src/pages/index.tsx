import React, {type ReactNode, useEffect, useRef, useState} from 'react';
import clsx from 'clsx';
import Link from '@docusaurus/Link';
import Layout from '@theme/Layout';
import Heading from '@theme/Heading';
import {
  FaLinkedin,
  FaGithub,
  FaEnvelope,
  FaDownload,
  FaCubes,
  FaCodeBranch,
  FaNetworkWired,
  FaDatabase,
  FaChartLine,
  FaServer,
} from 'react-icons/fa';

import styles from './index.module.css';

type StackGroup = {
  label: string;
  items: string[];
  icon: ReactNode;
  slotClass?: string;
};

type CareerExternalLink = {
  label: string;
  href: string;
};

type CareerStep = {
  role: string;
  company: string;
  period: string;
  summary: string;
  highlights: string;
  responsibilities: string[];
  focusLabel?: string;
  focusAreas?: string;
  proofLabel?: string;
  proofTo?: string;
  externalLinks?: CareerExternalLink[];
};

const TOP_STACK_GROUPS: StackGroup[] = [
  {
    label: 'Systems, Virtualization & Storage',
    items: [
      'Linux System Administrator',
      'Proxmox VE',
      'KVM',
      'VMware',
      'DCIM',
      'Ceph',
      'RustFS',
      'NFS',
      'Minio',
    ],
    icon: <FaServer size={15} className={styles.stackIcon} aria-hidden="true" />,
  },
  {
    label: 'Containers & Orchestration',
    items: ['Kubernetes', 'Docker', 'Podman', 'MetalLB', 'Longhorn', 'Velero', 'Ceph'],
    icon: <FaCubes size={15} className={styles.stackIcon} aria-hidden="true" />,
  },
  {
    label: 'CI/CD, GitOps & Automation',
    items: ['GitLab CI', 'GitHub Actions', 'ArgoCD', 'Helm', 'Ansible', 'SAST', 'DAST', 'SCA', 'VA'],
    icon: <FaCodeBranch size={15} className={styles.stackIcon} aria-hidden="true" />,
  },
];

const SIDE_STACK_GROUPS: StackGroup[] = [
  {
    label: 'Networking & DNS',
    items: [
      'Palo Alto Firewall',
      'pfSense',
      'Extreme Networks',
      'MikroTik',
      'CoreDNS',
      'PowerDNS',
      'BIND9',
      'Domain Management',
      'TLS Management',
      'Site-to-Site VPN',
      'BGP',
      'VLAN',
    ],
    icon: <FaNetworkWired size={15} className={styles.stackIcon} aria-hidden="true" />,
    slotClass: styles.stackMidLeftTop,
  },
  {
    label: 'Databases',
    items: ['PostgreSQL', 'MySQL', 'MariaDB', 'Percona Database'],
    icon: <FaDatabase size={15} className={styles.stackIcon} aria-hidden="true" />,
    slotClass: styles.stackMidLeftBottom,
  },
  {
    label: 'Observability',
    items: [
      'Prometheus',
      'Grafana',
      'Loki',
      'Promtail',
      'Fluent Bit',
      'Alertmanager',
      'Node/SNMP Exporter',
      'PMM',
      'Wazuh',
      'auditd',
      'k6',
    ],
    icon: <FaChartLine size={15} className={styles.stackIcon} aria-hidden="true" />,
    slotClass: styles.stackMidRightTop,
  },
  {
    label: 'Hosting & Mail Administration',
    items: ['cPanel/WHM', 'aaPanel', 'EasyPanel', 'Email Server Administration'],
    icon: <FaEnvelope size={15} className={styles.stackIcon} aria-hidden="true" />,
    slotClass: styles.stackMidRightBottom,
  },
];

function renderStackItems(items: string[]) {
  return (
    <ul className={styles.badgeList}>
      {items.map((item) => (
        <li key={item} className={styles.badge}>
          {item}
        </li>
      ))}
    </ul>
  );
}

const CAREER_STEPS: CareerStep[] = [
  {
    role: 'Site Reliability Engineer - DevSecOps',
    company: 'Government Agency',
    period: 'Jul 2026 - Present',
    summary:
      'Architecting HA Kubernetes clusters, HA databases, S3-compatible object storage, Velero disaster recovery, Ansible hardening (auditd, Wazuh), ArgoCD/Helm GitOps, and GitLab CI security gates (SAST, DAST, SCA, VA, k6) alongside centralized observability and PMM.',
    highlights: 'Added: HA Kubernetes, DevSecOps CI/CD gates, Infisical, Velero, PMM, Wazuh, k6',
    responsibilities: [
      'Architected, maintained, and rigorously performance-tested high-availability Kubernetes cluster infrastructure.',
      'Automated server provisioning, Linux security hardening (auditd, Wazuh), and cross-environment configuration validation using Ansible playbooks (IaC).',
      'Engineered high-availability database architectures, S3-compatible object storage platforms, and automated disaster recovery solutions (Velero).',
      'Implemented modern GitOps release workflows using ArgoCD and Helm charts to automate application deployments.',
      'Built standardized enterprise CI/CD pipelines (GitLab CI) integrated with security gates (SAST, DAST, SCA, VA, dependency/secret scanning) and automated k6 performance testing.',
      'Managed private container registries, hardened base image catalogs, and centralized secret management infrastructure (Infisical).',
      'Designed and deployed centralized observability platforms, log aggregation networks, and specialized database monitoring systems (PMM).',
      'Led production network/infrastructure incident response, execution of system recovery operations, and authored comprehensive Root Cause Analysis (RCA) reports and operational runbooks.',
    ],
    focusLabel: 'Key Focus Areas',
    focusAreas:
      'Kubernetes & Container Platforms, GitOps & Infrastructure as Code (IaC), DevSecOps & Secure CI/CD Pipelines, PostgreSQL HA & Disaster Recovery (Velero), Centralized Observability & Security Auditing, Container Registries & Secret Management (Infisical), Object Storage & Backup Solutions, Incident Response & RCA',
  },
  {
    role: 'DevOps Coordinator',
    company: 'PT Apik Media Inovasi',
    period: 'Mar 2026 - Nov 2026',
    summary:
      'Coordinated DevOps and IT operations, standardized technical SOPs, led Root Cause Analysis (RCA) for production outages, oversaw CI/CD and GitOps pull requests, and automated workflows across virtualization, DNS, hosting, and mail systems with Ansible and Bash.',
    highlights: 'Added: Technical SOPs, RCA leadership, PR/GitOps governance, cross-team automation',
    responsibilities: [
      'Coordinated DevOps engineering teams and IT operations to guarantee infrastructure alignment and daily operational reliability.',
      'Authored and standardized technical Standard Operating Procedures (SOP) governing infrastructure operations, deployment releases, maintenance schedules, monitoring, backups, and incident response.',
      'Spearheaded Root Cause Analysis (RCA) processes for infrastructure outages, isolating root causes, assessing impacts, executing resolutions, and defining preventative measures.',
      'Provided technical leadership and actionable insights to DevOps personnel to streamline troubleshooting, system enhancements, and service uptime.',
      'Managed high-availability and redundant IT environments, overseeing physical/virtual servers, virtualization platforms, DNS, hosting systems, cloud storage, VPNs, monitoring, and enterprise backup systems.',
      'Developed automated infrastructure workflows using Ansible and Bash, resolving complex system issues across hosting environments, mail servers, MySQL databases, and web applications.',
      'Oversaw CI/CD release pipelines and GitOps workflows, reviewing and approving pull requests to enforce code quality, compliance, and deployment security.',
    ],
    focusLabel: 'Key Focus Areas',
    focusAreas:
      'DevOps Coordination & Operations, Technical SOP Development, Incident Management & RCA, High-Availability Infrastructure, Infrastructure Automation, System & Network Troubleshooting, Monitoring & Backup Strategy, Server & Virtualization Administration',
  },
  {
    role: 'Network and System Administrator',
    company: 'PT Apik Media Inovasi',
    period: 'Apr 2021 - Mar 2026',
    summary:
      'Administered 45+ Linux servers and 15 Proxmox VE hypervisors with Ceph S3 storage, HA failover, container platforms, hosting panels (cPanel/WHM, aaPanel, EasyPanel), DNS (PowerDNS, CoreDNS, BIND9), mail servers, and full-stack Prometheus/Grafana/Loki observability.',
    highlights: 'Added: Linux sysadmin, Proxmox VE, Ceph, hosting & mail admin, Prometheus/Grafana/Loki',
    responsibilities: [
      'Administered production infrastructure spanning 45+ Linux servers, managing virtualization layers, DNS, hosting systems, monitoring platforms, backup systems, enterprise VPNs, mail servers, and cloud storage.',
      'Maintained 15 Proxmox VE hypervisors along with supporting virtual machines and storage clusters for core production workloads.',
      'Designed and maintained container platforms powering multiple internal and production-grade applications.',
      'Configured High Availability (HA), seamless failover, storage replication, and disaster recovery mechanisms across shared hosting setups, hypervisors, and storage architecture.',
      'Built full-stack observability and monitoring platforms using Grafana, Prometheus, Loki, Promtail, Node Exporter, SNMP Exporter, and custom telemetry exporters.',
      'Managed Ceph storage clusters, handling end-to-end deployment, health monitoring, capacity planning, and maintenance.',
      'Automated server provisioning and configuration management leveraging Ansible, Bash scripting, and Git repository controls.',
      'Delivered L3 technical support to diagnose and resolve complex issues across Linux OS, networking, DNS, mail services, databases, web servers, and virtualization environments.',
    ],
    focusLabel: 'Key Projects',
    focusAreas:
      'Ceph Object Storage (S3), Automated Backup Infrastructure, Centralized Monitoring & Logging Platform, ASN Lookup Plugin for CoreDNS, Internal Email Marketing Platform, Telegram Bot for Printer Automation, Technical Documentation Platform',
    proofLabel: 'Related Docs',
    proofTo: '/docs/category/cpanel-mail-exporter',
  },
  {
    role: 'Freelance Network Engineer',
    company: 'Bima Satria',
    period: 'Feb 2021 - Mar 2021',
    summary:
      'Mobilized from Jakarta to upgrade multi-site network infrastructure across 6 operational sites (Papua New Guinea, Maluku, Surabaya), deploying Palo Alto NGFWs, Extreme Networks switches, enterprise WAPs, and site-to-site VPNs back to HQ.',
    highlights: 'Added: Palo Alto NGFW, Extreme Networks, enterprise Wi-Fi, multi-site VPN',
    responsibilities: [
      'Engineered multi-site network infrastructure across 6 operational sites (Papua New Guinea, Maluku, Surabaya) and established secure site-to-site connectivity to HQ.',
      'Deployed and configured Palo Alto Next-Generation Firewalls, Extreme Networks switches, and enterprise Wireless Access Points (WAPs).',
    ],
    proofLabel: 'Read Field Post',
    proofTo: '/blog/multi-site-network-infrastructure',
  },
  {
    role: 'Freelance Web Developer',
    company: 'Al Qalam Foundation',
    period: 'Sep 2020 - Dec 2020',
    summary:
      'Transitioned into full-stack web development during the 2020 market slowdown, building custom landing pages, a digital library, and a news portal using WordPress, Laravel, PHP, HTML, CSS, and MySQL.',
    highlights: 'Added: Web development, Laravel/PHP, WordPress, MySQL, application-layer troubleshooting',
    responsibilities: [
      'Developed custom landing pages, a digital library, and a news portal utilizing WordPress, Laravel, PHP, HTML, CSS, and MySQL.',
    ],
    externalLinks: [
      {label: 'perpustakaanlppi.com', href: 'https://perpustakaanlppi.com'},
      {label: 'alqalamfoundation.org', href: 'https://alqalamfoundation.org'},
      {label: 'alqalamtravel.com', href: 'https://alqalamtravel.com'},
      {label: 'alqalam.sch.id', href: 'https://alqalam.sch.id'},
      {label: 'archcentrum.com', href: 'https://archcentrum.com'},
    ],
  },
  {
    role: 'Network Engineer',
    company: 'PT Ganesha Systems',
    period: 'Aug 2017 - Sep 2020',
    summary:
      'Started out in infrastructure deploying network setups for 80+ enterprise servers and 15+ branch rollouts, covering rack installations, structured cabling, VLAN routing/switching, and hardware troubleshooting.',
    highlights: 'Foundation: Data center cabling, VLAN routing & switching, enterprise network rollouts',
    responsibilities: [
      'Deployed and configured network infrastructure for 80+ enterprise servers and facilitated network rollouts across 15+ branch locations.',
      'Executed rack server installations, data center structured cabling, VLAN routing/switching, and network troubleshooting.',
    ],
  },
];

function HomepageHeader({onDownloadProfile}: {onDownloadProfile: () => void}) {
  return (
    <header className={clsx('hero bg-tech', styles.heroBanner)}>
      <div className="container">
        <img
          src="/img/my-1x1-converted.jpg"
          alt="Pandu Hakam"
          width={120}
          height={120}
          fetchPriority="high"
          className={styles.avatar}
        />

        <Heading as="h1" className="hero__title">
          Hello, I’m Pandu Hakam
        </Heading>
        <p className="hero__subtitle">
          Site Reliability Engineer (SRE) | DevSecOps
        </p>

        <div className={styles.iconButtons}>
          <a
            className={styles.iconLink}
            href="https://www.linkedin.com/in/pandu-hakam/"
            target="_blank"
            rel="noopener noreferrer"
            aria-label="LinkedIn"
          >
            <FaLinkedin size={26} aria-hidden="true" />
          </a>

          <a
            className={styles.iconLink}
            href="mailto:panduhakam25@gmail.com"
            aria-label="Email"
          >
            <FaEnvelope size={26} aria-hidden="true" />
          </a>

          <a
            className={styles.iconLink}
            href="https://github.com/pndhkm"
            target="_blank"
            rel="noopener noreferrer"
            aria-label="GitHub"
          >
            <FaGithub size={26} aria-hidden="true" />
          </a>

          <button
            type="button"
            className={styles.downloadProfileBtn}
            onClick={onDownloadProfile}
          >
            <FaDownload size={16} aria-hidden="true" />
            <span>Export CV (PDF)</span>
          </button>
        </div>
      </div>
    </header>
  );
}

export default function Home(): ReactNode {
  const [activeStep, setActiveStep] = useState<CareerStep | null>(null);
  const modalRef = useRef<HTMLDivElement | null>(null);
  const triggerRef = useRef<HTMLButtonElement | null>(null);

  const openModal = (step: CareerStep, trigger: HTMLButtonElement) => {
    triggerRef.current = trigger;
    setActiveStep(step);
  };

  const closeModal = () => {
    setActiveStep(null);
    triggerRef.current?.focus();
    triggerRef.current = null;
  };

  const handleDownloadProfile = () => {
    const previousTitle = document.title;
    const now = new Date();
    const yyyy = now.getFullYear();
    const mm = String(now.getMonth() + 1).padStart(2, '0');
    const dd = String(now.getDate()).padStart(2, '0');
    document.title = `CV_PANDU_HAKAM_${yyyy}-${mm}-${dd}`;
    const restoreTitle = () => {
      document.title = previousTitle;
    };
    window.addEventListener('afterprint', restoreTitle, {once: true});
    window.print();
  };

  useEffect(() => {
    if (!activeStep || !modalRef.current) return;

    const modal = modalRef.current;
    const focusable = modal.querySelectorAll<HTMLElement>(
      'button, [href], input, select, textarea, [tabindex]:not([tabindex="-1"])'
    );
    const first = focusable[0];
    const last = focusable[focusable.length - 1];
    const previousOverflow = document.body.style.overflow;
    document.body.style.overflow = 'hidden';
    first?.focus();

    const handleKeyDown = (event: KeyboardEvent) => {
      if (event.key === 'Escape') {
        closeModal();
        return;
      }
      if (event.key !== 'Tab' || focusable.length === 0) return;
      if (event.shiftKey && document.activeElement === first) {
        event.preventDefault();
        last?.focus();
      } else if (!event.shiftKey && document.activeElement === last) {
        event.preventDefault();
        first?.focus();
      }
    };

    modal.addEventListener('keydown', handleKeyDown);
    return () => {
      document.body.style.overflow = previousOverflow;
      modal.removeEventListener('keydown', handleKeyDown);
    };
  }, [activeStep]);

  return (
    <Layout
      title="Site Reliability Engineer (SRE) - DevSecOps"
      description="Pandu Hakam - Site Reliability Engineer (SRE) & DevSecOps with 9+ years of experience in Linux, Kubernetes, GitOps, observability, and networking.">
      <HomepageHeader onDownloadProfile={handleDownloadProfile} />
      <main>
        <div className={styles.mainContainer}>
          <section className={styles.matrixSection} aria-labelledby="about-heading">
            <div className={styles.matrixHeader}>
              <Heading as="h2" className={styles.matrixTitle}>
                Profile &amp; Technical Stack
              </Heading>
              <p className={styles.matrixHint}>Core engineering domains surrounding day-to-day operations</p>
            </div>

            <div className={styles.orbitGrid}>
              <article className={styles.aboutCenter}>
                <Heading as="h3" id="about-heading" className={styles.aboutTitle}>
                  About
                </Heading>
                <p className={styles.aboutMeta}>SRE · DevSecOps · 9+ Years Experience</p>
                <p className={styles.aboutText}>
                  Site Reliability Engineer (SRE) and DevSecOps specialist with 9+ years of IT
                  experience across enterprise networking, Linux systems administration,
                  virtualization, and container platforms.
                </p>
                <p className={styles.aboutText}>
                  Currently focused on high-availability Kubernetes clusters, HA databases, Ceph
                  S3-compatible object storage, GitOps release workflows, CI/CD security gates, and
                  centralized observability.
                </p>


              </article>

              <div className={styles.topRow}>
                {TOP_STACK_GROUPS.map((group) => (
                  <div key={group.label} className={styles.stackNode}>
                    <div className={styles.stackHeader}>
                      {group.icon}
                      <Heading as="h3" className={styles.stackLabel}>
                        {group.label}
                      </Heading>
                    </div>
                    {renderStackItems(group.items)}
                  </div>
                ))}
              </div>

              {SIDE_STACK_GROUPS.map((group) => (
                <div key={group.label} className={clsx(styles.stackNode, group.slotClass)}>
                  <div className={styles.stackHeader}>
                    {group.icon}
                    <Heading as="h3" className={styles.stackLabel}>
                      {group.label}
                    </Heading>
                  </div>
                  {renderStackItems(group.items)}
                </div>
              ))}
            </div>
          </section>

          <section className={styles.careerSection} aria-labelledby="career-heading">
            <div className={styles.careerHeader}>
              <div>
                <Heading as="h2" id="career-heading" className={styles.sectionTitle}>
                  Career Progression
                </Heading>
                <p className={styles.careerLead}>
                  Started in enterprise networking in 2017, moved into web development during the
                  2020 market slowdown, spent five years operating Linux, virtualization, storage,
                  hosting, and monitoring in production, and transitioned into DevOps coordination
                  and SRE DevSecOps.
                </p>
              </div>
              <nav className={styles.workNav} aria-label="Documentation shortcuts">
                <Link className={styles.inlineLink} to="/projects">
                  Projects
                </Link>
                <Link className={styles.inlineLink} to="/docs/intro">
                  Tutorials
                </Link>
                <Link className={styles.inlineLink} to="/blog">
                  Blog
                </Link>
              </nav>
            </div>

            <ol className={styles.timeline}>
              {CAREER_STEPS.map((step) => (
                <li key={`${step.role}-${step.period}`} className={styles.timelineItem}>
                  <div className={styles.timelineCard}>
                    <div className={styles.timelineTop}>
                      <div>
                        <Heading as="h3" className={styles.timelineRole}>
                          {step.role}
                        </Heading>
                        <p className={styles.timelineCompany}>{step.company}</p>
                      </div>
                      <span className={styles.timelinePeriod}>{step.period}</span>
                    </div>
                    <p className={styles.timelineSummary}>{step.summary}</p>
                    <div className={styles.timelineFooter}>
                      <span className={styles.timelineHighlights}>{step.highlights}</span>
                      <div className={styles.timelineActions}>
                        {step.proofTo && step.proofLabel && (
                          <Link className={styles.proofLink} to={step.proofTo}>
                            {step.proofLabel}
                          </Link>
                        )}
                        <button
                          type="button"
                          className={clsx('button button--secondary button--sm', styles.respBtn)}
                          onClick={(event) => openModal(step, event.currentTarget)}
                        >
                          Responsibilities
                        </button>
                      </div>
                    </div>
                  </div>
                </li>
              ))}
            </ol>
          </section>
        </div>
      </main>

      {activeStep && (
        <div
          className={styles.modalBackdrop}
          onClick={(event) => {
            if (event.target === event.currentTarget) {
              closeModal();
            }
          }}
        >
          <div
            ref={modalRef}
            className={styles.modalDialog}
            role="dialog"
            aria-modal="true"
            aria-labelledby="responsibilities-modal-title"
          >
            <div className={styles.modalHeader}>
              <div>
                <Heading as="h2" id="responsibilities-modal-title" className={styles.modalTitle}>
                  {activeStep.role}
                </Heading>
                <p className={styles.modalMeta}>
                  {activeStep.company} · {activeStep.period}
                </p>
              </div>
              <button
                type="button"
                className={styles.modalCloseBtn}
                aria-label="Close responsibilities modal"
                onClick={closeModal}
              >
                <span aria-hidden="true">×</span>
              </button>
            </div>

            <p className={styles.modalSubheading}>Responsibilities</p>
            <ul className={styles.modalList}>
              {activeStep.responsibilities.map((item) => (
                <li key={item} className={styles.modalListItem}>
                  {item}
                </li>
              ))}
            </ul>

            {activeStep.externalLinks && activeStep.externalLinks.length > 0 && (
              <div className={styles.modalLinksSection}>
                <p className={styles.modalSubheading}>Websites</p>
                <div className={styles.externalLinksRow}>
                  {activeStep.externalLinks.map((item) => (
                    <a
                      key={item.href}
                      href={item.href}
                      target="_blank"
                      rel="noopener noreferrer"
                      className={styles.externalLink}
                    >
                      {item.label}
                    </a>
                  ))}
                </div>
              </div>
            )}

            {activeStep.focusAreas && (
              <div className={styles.modalFocusBox}>
                <span className={styles.modalFocusLabel}>
                  {activeStep.focusLabel ?? 'Key Focus Areas'}
                </span>
                <p className={styles.modalFocusText}>{activeStep.focusAreas}</p>
              </div>
            )}

            <div className={styles.modalFooter}>
              <button
                type="button"
                className={clsx('button button--primary button--md', styles.modalFooterBtn)}
                onClick={closeModal}
              >
                Close
              </button>
            </div>
          </div>
        </div>
      )}

      <section className={styles.printResume} aria-hidden="true">
        <table className={styles.printTable}>
          <thead>
            <tr>
              <td className={styles.printPageSpacer} />
            </tr>
          </thead>
          <tbody>
            <tr>
              <td className={styles.printBodyCell}>
                <header className={styles.printHeader}>
          <p className={styles.printName}>PANDU HAKAM</p>
          <p className={styles.printRole}>Site Reliability Engineer (SRE) - DevSecOps</p>
          <p className={styles.printContact}>
            panduhakam25@gmail.com | github.com/pndhkm | linkedin.com/in/pandu-hakam |
            pndhkm.github.io
          </p>
        </header>

        <div className={styles.printSection}>
          <h2 className={styles.printSectionTitle}>Summary</h2>
          <p className={styles.printText}>
            Site Reliability Engineer (SRE) and DevSecOps specialist with 9+ years of IT experience
            bridging networking, web development, Linux systems administration, and DevOps
            orchestration. Experienced in low-level network debugging, application build pipelines,
            database optimization, Ansible workflow automation, technical SOPs, and incident
            management.
          </p>
          <p className={styles.printText}>
            Currently focused on architecting and managing high-availability (HA) Kubernetes
            clusters, HA database clusters, S3-compatible object storage, GitOps deployment
            workflows, secure CI/CD pipelines with integrated security gates, automated failover,
            disaster recovery, centralized observability, and Root Cause Analysis (RCA).
          </p>
        </div>

        <div className={styles.printSection}>
          <h2 className={styles.printSectionTitle}>Experience</h2>
          {CAREER_STEPS.map((step) => (
            <div key={`print-${step.role}-${step.period}`} className={styles.printExpItem}>
              <div className={styles.printExpTop}>
                <span>{step.role}</span>
                <span>{step.period}</span>
              </div>
              <div className={styles.printExpSub}>{step.company}</div>
              <ul className={styles.printList}>
                {step.responsibilities.map((item) => (
                  <li key={item}>{item}</li>
                ))}
              </ul>
              {step.externalLinks && step.externalLinks.length > 0 && (
                <p className={styles.printMetaLine}>
                  <strong>Websites:</strong>{' '}
                  {step.externalLinks.map((link) => link.label).join(', ')}
                </p>
              )}
              {step.focusAreas && (
                <p className={styles.printMetaLine}>
                  <strong>{step.focusLabel ?? 'Key Focus Areas'}:</strong> {step.focusAreas}
                </p>
              )}
            </div>
          ))}
        </div>

        <div className={styles.printSection}>
          <h2 className={styles.printSectionTitle}>Education</h2>
          <div className={styles.printExpTop}>
            <span>Indraprasta University, Jakarta</span>
            <span>Aug 2020 - Sep 2024</span>
          </div>
          <p className={styles.printText}>
            Bachelor of Science in Informatics Engineering - GPA: 3.61 / 4.00
          </p>
        </div>

        <div className={styles.printSection}>
          <h2 className={styles.printSectionTitle}>Technical Skills</h2>
          {[...TOP_STACK_GROUPS, ...SIDE_STACK_GROUPS].map((group) => (
            <p key={`print-${group.label}`} className={styles.printSkillRow}>
              <strong>{group.label}:</strong> {group.items.join(', ')}
            </p>
          ))}
        </div>
              </td>
            </tr>
          </tbody>
          <tfoot>
            <tr>
              <td className={styles.printPageSpacer} />
            </tr>
          </tfoot>
        </table>
      </section>
    </Layout>
  );
}
