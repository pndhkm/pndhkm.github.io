import React from 'react';
import clsx from 'clsx';
import Layout from '@theme/Layout';
import Link from '@docusaurus/Link';
import Heading from '@theme/Heading';

import styles from './projects.module.css';

type BlogTag = {
  label: string;
  permalink: string;
};

type BlogPost = {
  source: string;
  title: string;
  permalink: string;
  description?: string;
  date?: string;
  formattedDate?: string;
  tags?: BlogTag[];
};

type DocEntry = {
  id: string;
};

type ExternalLinks = {
  siteUrl?: string;
  docsUrl?: string;
};

const EXTERNAL_PROJECT_LINKS: Record<string, ExternalLinks> = {
  'undang-xyz': {
    siteUrl: 'https://undang.xyz',
    docsUrl: 'https://docs.undang.xyz',
  },
};

const blogReq = require.context(
  '@generated/docusaurus-plugin-content-blog/default',
  false,
  /site-blog-.*\.json$/
);
const rawBlogPosts = blogReq.keys().map((key) => blogReq(key));
const allBlogPosts = rawBlogPosts.flatMap((p) => (Array.isArray(p) ? p : [p])) as BlogPost[];
const blogMap = allBlogPosts.reduce<Record<string, BlogPost>>((acc, post) => {
  if (post?.source && !acc[post.source]) {
    acc[post.source] = post;
  }
  return acc;
}, {});
const blogPosts = Object.values(blogMap);

const docsReq = require.context(
  '@generated/docusaurus-plugin-content-docs/default',
  false,
  /.*\.json$/
);
const rawDocs = docsReq.keys().map((key) => docsReq(key));
const allDocs = rawDocs.flatMap((d) => (Array.isArray(d) ? d : [d])) as DocEntry[];
const docsMap = allDocs.reduce<Record<string, DocEntry>>((acc, doc) => {
  if (doc?.id && !acc[doc.id]) {
    acc[doc.id] = doc;
  }
  return acc;
}, {});
const docsPosts = Object.values(docsMap);

const projectPosts = blogPosts
  .filter(
    (p) =>
      typeof p.title === 'string' &&
      typeof p.permalink === 'string' &&
      Array.isArray(p.tags) &&
      p.tags.some((t) => t && t.label === 'project')
  )
  .sort((a, b) => {
    const timeA = a.date ? new Date(a.date).getTime() : 0;
    const timeB = b.date ? new Date(b.date).getTime() : 0;
    return timeB - timeA;
  });

function formatProjectDate(dateStr?: string): string {
  if (!dateStr) return '';
  const date = new Date(dateStr);
  if (Number.isNaN(date.getTime())) return '';
  return new Intl.DateTimeFormat('en-US', {
    month: 'short',
    day: 'numeric',
    year: 'numeric',
    timeZone: 'UTC',
  }).format(date);
}

function cleanDescription(text?: string): string {
  if (!text) return '';
  return text.replace(/\s*Read the full tutorial at\s+.*$/i, '').trim();
}

export default function ProjectsPage() {
  return (
    <Layout
      title="Projects"
      description="Production platforms, infrastructure tooling, and engineering projects by Pandu Hakam.">
      <main className={styles.pageContainer}>
        <header className={styles.pageHeader}>
          <Heading as="h1" className={styles.pageTitle}>
            Projects
          </Heading>
          <p className={styles.pageLead}>
            Production applications, telemetry exporters, DNS plugins, and network deployments.
          </p>
        </header>

        {projectPosts.length === 0 ? (
          <div className={styles.emptyState}>
            <p>No projects published yet. Check the blog for upcoming engineering notes.</p>
            <Link className={clsx('button button--primary button--md', styles.actionBtn)} to="/blog">
              Open Blog
            </Link>
          </div>
        ) : (
          <div className={styles.grid}>
            {projectPosts.map((post) => {
              const blogSlug = post.permalink.split('/').filter(Boolean).pop() ?? '';
              const formattedDate = post.formattedDate ?? formatProjectDate(post.date);
              const summary = cleanDescription(post.description);
              const displayTags = (post.tags ?? []).filter(
                (t) => t && t.label && t.label.toLowerCase() !== 'project'
              );
              const hasTutorial = docsPosts.some(
                (doc) =>
                  typeof doc.id === 'string' &&
                  blogSlug &&
                  doc.id.toLowerCase().includes(blogSlug.toLowerCase())
              );
              const external = EXTERNAL_PROJECT_LINKS[blogSlug];

              return (
                <article className={styles.card} key={post.source}>
                  <div>
                    {formattedDate && (
                      <div className={styles.metaRow}>
                        <time className={styles.dateText} dateTime={post.date}>
                          {formattedDate}
                        </time>
                      </div>
                    )}

                    <Heading as="h2" className={styles.cardTitle}>
                      <Link className={styles.cardTitleLink} to={post.permalink}>
                        {post.title}
                      </Link>
                    </Heading>

                    {summary && <p className={styles.cardDescription}>{summary}</p>}

                    {displayTags.length > 0 && (
                      <div className={styles.tagList}>
                        {displayTags.map((tag) => (
                          <Link key={tag.label} to={tag.permalink} className={styles.tag}>
                            {tag.label}
                          </Link>
                        ))}
                      </div>
                    )}
                  </div>

                  <div className={styles.actions}>
                    <Link
                      to={post.permalink}
                      className={clsx('button button--primary button--md', styles.actionBtn)}
                    >
                      Read Post
                    </Link>

                    {hasTutorial && blogSlug && (
                      <Link
                        to={`/docs/category/${blogSlug}`}
                        className={clsx('button button--secondary button--md', styles.actionBtn)}
                      >
                        Tutorial
                      </Link>
                    )}

                    {external?.docsUrl && (
                      <a
                        href={external.docsUrl}
                        target="_blank"
                        rel="noopener noreferrer"
                        className={clsx('button button--secondary button--md', styles.actionBtn)}
                      >
                        Docs
                      </a>
                    )}

                    {external?.siteUrl && (
                      <a
                        href={external.siteUrl}
                        target="_blank"
                        rel="noopener noreferrer"
                        className={clsx('button button--secondary button--md', styles.actionBtn)}
                      >
                        Live Site
                      </a>
                    )}
                  </div>
                </article>
              );
            })}
          </div>
        )}
      </main>
    </Layout>
  );
}
