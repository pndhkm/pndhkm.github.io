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

import {
  HOMEPAGE_COPY,
  type CareerStep,
  type HomepageCopy,
  type HomepageLang,
  type StackGroupText,
} from '../data/homepageContent';
import styles from './index.module.css';

const LANG_STORAGE_KEY = 'pndhkm_homepage_lang';
const TOP_STACK_IDS = new Set<StackGroupText['id']>(['systems', 'containers', 'cicd']);

const STACK_META: Record<StackGroupText['id'], {icon: ReactNode; slotClass?: string}> = {
  systems: {
    icon: <FaServer size={15} className={styles.stackIcon} aria-hidden="true" />,
  },
  containers: {
    icon: <FaCubes size={15} className={styles.stackIcon} aria-hidden="true" />,
  },
  cicd: {
    icon: <FaCodeBranch size={15} className={styles.stackIcon} aria-hidden="true" />,
  },
  networking: {
    icon: <FaNetworkWired size={15} className={styles.stackIcon} aria-hidden="true" />,
    slotClass: styles.stackMidLeftTop,
  },
  databases: {
    icon: <FaDatabase size={15} className={styles.stackIcon} aria-hidden="true" />,
    slotClass: styles.stackMidLeftBottom,
  },
  observability: {
    icon: <FaChartLine size={15} className={styles.stackIcon} aria-hidden="true" />,
    slotClass: styles.stackMidRightTop,
  },
  hosting: {
    icon: <FaEnvelope size={15} className={styles.stackIcon} aria-hidden="true" />,
    slotClass: styles.stackMidRightBottom,
  },
};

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

function isHomepageLang(value: string | null): value is HomepageLang {
  return value === 'en' || value === 'id';
}

function HomepageHeader({
  copy,
  onDownloadProfile,
}: {
  copy: HomepageCopy;
  onDownloadProfile: () => void;
}) {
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
          {copy.hero.greeting}
        </Heading>
        <p className="hero__subtitle">{copy.hero.subtitle}</p>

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
            <span>{copy.hero.exportCv}</span>
          </button>
        </div>
      </div>
    </header>
  );
}

export default function Home(): ReactNode {
  const [lang, setLang] = useState<HomepageLang>('en');
  const [activeStepId, setActiveStepId] = useState<string | null>(null);
  const [hideLangDock, setHideLangDock] = useState(false);
  const modalRef = useRef<HTMLDivElement | null>(null);
  const triggerRef = useRef<HTMLButtonElement | null>(null);

  const copy = HOMEPAGE_COPY[lang];
  const topStackGroups = copy.stackGroups.filter((group) => TOP_STACK_IDS.has(group.id));
  const sideStackGroups = copy.stackGroups.filter((group) => !TOP_STACK_IDS.has(group.id));
  const activeStep: CareerStep | null =
    activeStepId ? copy.careerSteps.find((step) => step.id === activeStepId) ?? null : null;

  useEffect(() => {
    const queryLang = new URLSearchParams(window.location.search).get('lang');
    if (isHomepageLang(queryLang)) {
      setLang(queryLang);
      return;
    }
    try {
      const savedLang = window.localStorage.getItem(LANG_STORAGE_KEY);
      if (isHomepageLang(savedLang)) {
        setLang(savedLang);
      }
    } catch {
      // Ignore storage access restrictions and keep default locale.
    }
  }, []);

  useEffect(() => {
    const footer = document.querySelector('footer.footer');
    if (!footer) return;

    if (typeof IntersectionObserver !== 'undefined') {
      const observer = new IntersectionObserver(
        ([entry]) => {
          setHideLangDock(entry.isIntersecting);
        },
        {threshold: 0.05}
      );
      observer.observe(footer);
      return () => observer.disconnect();
    }

    const handleScroll = () => {
      const rect = footer.getBoundingClientRect();
      setHideLangDock(rect.top < window.innerHeight);
    };
    handleScroll();
    window.addEventListener('scroll', handleScroll, {passive: true});
    return () => window.removeEventListener('scroll', handleScroll);
  }, []);

  const handleSelectLang = (nextLang: HomepageLang) => {
    setLang(nextLang);
    try {
      window.localStorage.setItem(LANG_STORAGE_KEY, nextLang);
    } catch {
      // Ignore storage access restrictions.
    }
    const url = new URL(window.location.href);
    if (nextLang === 'en') {
      url.searchParams.delete('lang');
    } else {
      url.searchParams.set('lang', nextLang);
    }
    window.history.replaceState({}, '', `${url.pathname}${url.search}${url.hash}`);
  };

  const openModal = (step: CareerStep, trigger: HTMLButtonElement) => {
    triggerRef.current = trigger;
    setActiveStepId(step.id);
  };

  const closeModal = () => {
    setActiveStepId(null);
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
    if (!activeStepId || !modalRef.current) return;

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
  }, [activeStepId]);

  return (
    <Layout title={copy.layoutTitle} description={copy.layoutDescription}>
      <HomepageHeader copy={copy} onDownloadProfile={handleDownloadProfile} />
      <main lang={lang}>
        <div className={styles.mainContainer}>
          <section className={styles.matrixSection} aria-labelledby="about-heading">
            <div className={styles.matrixHeader}>
              <Heading as="h2" className={styles.matrixTitle}>
                {copy.profileSection.title}
              </Heading>
              <p className={styles.matrixHint}>{copy.profileSection.hint}</p>
            </div>

            <div className={styles.orbitGrid}>
              <article className={styles.aboutCenter}>
                <Heading as="h3" id="about-heading" className={styles.aboutTitle}>
                  {copy.profileSection.aboutTitle}
                </Heading>
                <p className={styles.aboutMeta}>{copy.profileSection.aboutMeta}</p>
                {copy.profileSection.aboutParagraphs.map((paragraph) => (
                  <p key={paragraph} className={styles.aboutText}>
                    {paragraph}
                  </p>
                ))}
              </article>

              <div className={styles.topRow}>
                {topStackGroups.map((group) => (
                  <div key={group.id} className={styles.stackNode}>
                    <div className={styles.stackHeader}>
                      {STACK_META[group.id].icon}
                      <Heading as="h3" className={styles.stackLabel}>
                        {group.label}
                      </Heading>
                    </div>
                    {renderStackItems(group.items)}
                  </div>
                ))}
              </div>

              {sideStackGroups.map((group) => (
                <div
                  key={group.id}
                  className={clsx(styles.stackNode, STACK_META[group.id].slotClass)}
                >
                  <div className={styles.stackHeader}>
                    {STACK_META[group.id].icon}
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
                  {copy.careerSection.title}
                </Heading>
                <p className={styles.careerLead}>{copy.careerSection.lead}</p>
              </div>
            </div>

            <ol className={styles.timeline}>
              {copy.careerSteps.map((step) => (
                <li key={step.id} className={styles.timelineItem}>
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
                          {copy.careerSection.responsibilitiesButton}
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

      <div
        className={clsx(styles.langDock, hideLangDock && styles.langDockHidden)}
        aria-hidden={hideLangDock || undefined}
      >
        <div className={styles.langSwitch} role="group" aria-label={copy.langSwitchAriaLabel}>
          {(['en', 'id'] as const).map((code) => {
            const isActive = lang === code;
            return (
              <button
                key={code}
                type="button"
                className={clsx(styles.langBtn, isActive && styles.langBtnActive)}
                aria-pressed={isActive}
                aria-label={copy.langOptions[code].label}
                tabIndex={hideLangDock ? -1 : undefined}
                onClick={() => handleSelectLang(code)}
              >
                {copy.langOptions[code].short}
              </button>
            );
          })}
        </div>
      </div>

      {activeStep && (
        <div
          className={styles.modalBackdrop}
          lang={lang}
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
                aria-label={copy.modal.closeAriaLabel}
                onClick={closeModal}
              >
                <span aria-hidden="true">×</span>
              </button>
            </div>

            <p className={styles.modalSubheading}>{copy.modal.responsibilitiesHeading}</p>
            <ul className={styles.modalList}>
              {activeStep.responsibilities.map((item) => (
                <li key={item} className={styles.modalListItem}>
                  {item}
                </li>
              ))}
            </ul>

            {activeStep.externalLinks && activeStep.externalLinks.length > 0 && (
              <div className={styles.modalLinksSection}>
                <p className={styles.modalSubheading}>{copy.modal.websitesHeading}</p>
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
                  {activeStep.focusLabel ?? copy.careerSection.defaultFocusLabel}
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
                {copy.modal.closeButton}
              </button>
            </div>
          </div>
        </div>
      )}

      <section className={styles.printResume} aria-hidden="true" lang={lang}>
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
                  <p className={styles.printRole}>{copy.printCv.role}</p>
                  <p className={styles.printContact}>
                    panduhakam25@gmail.com | github.com/pndhkm | linkedin.com/in/pandu-hakam |
                    pndhkm.github.io
                  </p>
                </header>

                <div className={styles.printSection}>
                  <h2 className={styles.printSectionTitle}>{copy.printCv.summaryTitle}</h2>
                  {copy.printCv.summaryParagraphs.map((paragraph) => (
                    <p key={paragraph} className={styles.printText}>
                      {paragraph}
                    </p>
                  ))}
                </div>

                <div className={styles.printSection}>
                  <h2 className={styles.printSectionTitle}>{copy.printCv.experienceTitle}</h2>
                  {copy.careerSteps.map((step) => (
                    <div key={`print-${step.id}`} className={styles.printExpItem}>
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
                          <strong>{copy.printCv.websitesLabel}:</strong>{' '}
                          {step.externalLinks.map((link) => link.label).join(', ')}
                        </p>
                      )}
                      {step.focusAreas && (
                        <p className={styles.printMetaLine}>
                          <strong>{step.focusLabel ?? copy.careerSection.defaultFocusLabel}:</strong>{' '}
                          {step.focusAreas}
                        </p>
                      )}
                    </div>
                  ))}
                </div>

                <div className={styles.printSection}>
                  <h2 className={styles.printSectionTitle}>{copy.printCv.educationTitle}</h2>
                  <div className={styles.printExpTop}>
                    <span>{copy.printCv.university}</span>
                    <span>{copy.printCv.educationPeriod}</span>
                  </div>
                  <p className={styles.printText}>{copy.printCv.degree}</p>
                </div>

                <div className={styles.printSection}>
                  <h2 className={styles.printSectionTitle}>{copy.printCv.skillsTitle}</h2>
                  {copy.stackGroups.map((group) => (
                    <p key={`print-${group.id}`} className={styles.printSkillRow}>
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
