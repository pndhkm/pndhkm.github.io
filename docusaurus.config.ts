import {themes as prismThemes} from 'prism-react-renderer';
import type {Config} from '@docusaurus/types';
import type * as Preset from '@docusaurus/preset-classic';

const organizationName = "pndhkm";
const projectName = "pndhkm.github.io"; 

const config: Config = {
  title: 'Pandu Hakam',
  tagline: 'Site Reliability Engineer (SRE) - DevSecOps',
  favicon: 'img/my-1x1-converted.jpg',

  future: {
    v4: true, 
  },

  url: `https://${organizationName}.github.io`,
  baseUrl: `/`, 
  organizationName,
  projectName,

  // When Docusaurus finds broken links, treat them as warnings instead of build-stopping errors
  onBrokenLinks: 'warn',
  onBrokenMarkdownLinks: 'warn',

  i18n: {
    defaultLocale: 'en',
    locales: ['en'],
  },

  presets: [
    [
      "classic",
      {
        docs: {
          sidebarPath: './sidebars.ts',
          editUrl: `https://github.com/${organizationName}/${projectName}/tree/main/`,
        },
        blog: {
          showReadingTime: true,
          feedOptions: {
            type: ['rss', 'atom'],
            xslt: true,
          },
          editUrl: `https://github.com/${organizationName}/${projectName}/tree/main/`,
        },
        theme: {
          customCss: './src/css/custom.css',
        },
      },
    ],
  ],

  plugins: [
    [
      '@docusaurus/plugin-content-docs',
      {
        id: 'labs',
        path: 'labs',
        routeBasePath: 'labs',
        sidebarPath: './sidebarsLabs.ts',
        editUrl: `https://github.com/${organizationName}/${projectName}/tree/main/`,
      },
    ],
  ],

 
  themeConfig: {
    image: 'img/my-1x1-converted.jpg',
    navbar: {
      title: 'Pandu Hakam',
      items: [
        {
          type: 'docSidebar',
          sidebarId: 'tutorialSidebar',
          position: 'left',
          label: 'Tutorial',
        },
        {
          type: 'docSidebar',
          sidebarId: 'labSidebar',
          docsPluginId: 'labs',
          position: 'left',
          label: 'Lab',
        },
        {to: '/blog', label: 'Blog', position: 'left'},
        {to: '/projects', label: 'Projects', position: 'left'},
        {
          href: 'https://github.com/pndhkm',
          position: 'right',
          className: 'header-github-link',
          'aria-label': 'GitHub profile',
        },
        {
          href: 'https://www.linkedin.com/in/pandu-hakam/',
          position: 'right',
          className: 'header-linkedin-link',
          'aria-label': 'LinkedIn profile',
        },
      ],
    },
    footer: {
      style: 'dark',
      links: [
        {
          title: 'Documentation',
          items: [
            {
              label: 'Tutorials',
              to: '/docs/intro',
            },
            {
              label: 'DevSecOps Labs',
              to: '/labs/intro',
            },
          ],
        },
        {
          title: 'Work & Writing',
          items: [
            {
              label: 'Projects',
              to: '/projects',
            },
            {
              label: 'Blog',
              to: '/blog',
            },
          ],
        },
        {
          title: 'Connect',
          items: [
            {
              label: 'GitHub',
              href: 'https://github.com/pndhkm',
            },
            {
              label: 'LinkedIn',
              href: 'https://www.linkedin.com/in/pandu-hakam/',
            },
            {
              label: 'Email',
              href: 'mailto:panduhakam25@gmail.com',
            },
          ],
        },
      ],
      copyright: `Copyright © ${new Date().getFullYear()} Pandu Hakam.`,
    },
    
    prism: {
      theme: prismThemes.github,
      darkTheme: prismThemes.dracula,
    },
    
  } satisfies Preset.ThemeConfig,
  
  markdown: {
    mermaid: true,
  },
  themes: [
    '@docusaurus/theme-mermaid',
    [
      '@easyops-cn/docusaurus-search-local',
      {
        hashed: true,
        indexDocs: true,
        indexBlog: true,
        indexPages: true,
        docsRouteBasePath: ['docs', 'labs'],
        docsDir: ['docs', 'labs'],
        language: ['en'],
        highlightSearchTermsOnTargetPage: true,
        explicitSearchResultPath: true,
        searchBarPosition: 'right',
      },
    ],
  ],
  
};

export default config;
