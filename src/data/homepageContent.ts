export type HomepageLang = 'en' | 'id';

export type StackGroupText = {
  id: 'systems' | 'containers' | 'cicd' | 'networking' | 'databases' | 'observability' | 'hosting';
  label: string;
  items: string[];
};

export type CareerExternalLink = {
  label: string;
  href: string;
};

export type CareerStep = {
  id: string;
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

export type HomepageCopy = {
  layoutTitle: string;
  layoutDescription: string;
  langSwitchAriaLabel: string;
  langOptions: {
    en: {short: string; label: string};
    id: {short: string; label: string};
  };
  hero: {
    greeting: string;
    subtitle: string;
    exportCv: string;
  };
  profileSection: {
    title: string;
    hint: string;
    aboutTitle: string;
    aboutMeta: string;
    aboutParagraphs: string[];
  };
  stackGroups: StackGroupText[];
  careerSection: {
    title: string;
    lead: string;
    responsibilitiesButton: string;
    defaultFocusLabel: string;
  };
  modal: {
    closeAriaLabel: string;
    responsibilitiesHeading: string;
    websitesHeading: string;
    closeButton: string;
  };
  printCv: {
    role: string;
    summaryTitle: string;
    summaryParagraphs: string[];
    experienceTitle: string;
    websitesLabel: string;
    educationTitle: string;
    university: string;
    educationPeriod: string;
    degree: string;
    skillsTitle: string;
  };
  careerSteps: CareerStep[];
};

export const HOMEPAGE_COPY: Record<HomepageLang, HomepageCopy> = {
  en: {
    layoutTitle: 'Site Reliability Engineer (SRE) - DevSecOps',
    layoutDescription:
      'Pandu Hakam - Site Reliability Engineer (SRE) & DevSecOps with 9+ years of experience in Linux, Kubernetes, GitOps, observability, and networking.',
    langSwitchAriaLabel: 'Homepage language',
    langOptions: {
      en: {short: 'EN', label: 'English (EN)'},
      id: {short: 'ID', label: 'Bahasa Indonesia (ID)'},
    },
    hero: {
      greeting: 'Hello, I’m Pandu Hakam',
      subtitle: 'Site Reliability Engineer (SRE) | DevSecOps',
      exportCv: 'Export CV (PDF)',
    },
    profileSection: {
      title: 'Profile & Technical Stack',
      hint: 'Core engineering domains in day-to-day operations',
      aboutTitle: 'About',
      aboutMeta: 'SRE · DevSecOps · 9+ Years Experience',
      aboutParagraphs: [
        'Site Reliability Engineer (SRE) and DevSecOps specialist with 9+ years of IT experience across enterprise networking, Linux systems administration, virtualization, and container platforms.',
        'Currently focused on high-availability Kubernetes clusters, HA databases, Ceph S3-compatible object storage, GitOps release workflows, CI/CD security gates, and centralized observability.',
      ],
    },
    stackGroups: [
      {
        id: 'systems',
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
      },
      {
        id: 'containers',
        label: 'Containers & Orchestration',
        items: ['Kubernetes', 'Docker', 'Podman', 'MetalLB', 'Longhorn', 'Velero'],
      },
      {
        id: 'cicd',
        label: 'CI/CD, GitOps & Automation',
        items: ['GitLab CI', 'GitHub Actions', 'ArgoCD', 'Helm', 'Ansible', 'SAST', 'DAST', 'SCA', 'VA'],
      },
      {
        id: 'networking',
        label: 'Networking & DNS',
        items: [
          'Palo Alto Firewall',
          'OPNsense',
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
      },
      {
        id: 'databases',
        label: 'Databases',
        items: ['PostgreSQL', 'MySQL', 'MariaDB', 'Percona Database'],
      },
      {
        id: 'observability',
        label: 'Observability',
        items: [
          'Prometheus',
          'VictoriaMetrics',
          'Grafana',
          'OpenSearch',
          'Loki',
          'Promtail',
          'Fluent Bit',
          'Alertmanager',
          'Blackbox Exporter',
          'Node/SNMP Exporter',
          'GitLab CI Exporter',
          'PMM',
          'Logporter',
          'Logrotate',
          'Wazuh',
          'auditd',
          'k6',
        ],
      },
      {
        id: 'hosting',
        label: 'Hosting & Mail Administration',
        items: ['cPanel/WHM', 'aaPanel', 'EasyPanel', 'Email Server Administration'],
      },
    ],
    careerSection: {
      title: 'Career Progression',
      lead:
        'Started in enterprise networking and Linux infrastructure in 2017, worked on web development in 2020, spent five years running Linux, virtualization, storage, hosting, and monitoring in production, then moved into DevOps coordination and SRE DevSecOps.',
      responsibilitiesButton: 'Role Details',
      defaultFocusLabel: 'Key Focus Areas',
    },
    modal: {
      closeAriaLabel: 'Close role details modal',
      responsibilitiesHeading: 'Scope of Work',
      websitesHeading: 'Websites',
      closeButton: 'Close',
    },
    printCv: {
      role: 'Site Reliability Engineer (SRE) - DevSecOps',
      summaryTitle: 'Summary',
      summaryParagraphs: [
        'Site Reliability Engineer (SRE) and DevSecOps specialist with 9+ years of IT experience bridging enterprise networking, Linux systems administration, domain & IP management, data center operations, web development, and DevOps. Experienced in low-level network debugging, application build pipelines, database tuning, IaC automation, technical SOPs, and incident response.',
        'Currently focused on designing and operating high-availability (HA) Kubernetes clusters, HA database clusters, S3-compatible object storage, disaster recovery, IaC, declarative GitOps workflows, CI/CD pipelines with security gates, centralized observability & logs, and Root Cause Analysis (RCA).',
      ],
      experienceTitle: 'Experience',
      websitesLabel: 'Websites',
      educationTitle: 'Education',
      university: 'Indraprasta University, Jakarta',
      educationPeriod: 'Aug 2020 - Sep 2024',
      degree: 'Bachelor of Science in Informatics Engineering - GPA: 3.61 / 4.00',
      skillsTitle: 'Technical Skills',
    },
    careerSteps: [
      {
        id: 'sre-gov-2026',
        role: 'Site Reliability Engineer - DevSecOps',
        company: 'Government Agency',
        period: 'Jul 2026 - Present',
        summary:
          'Designing HA Kubernetes clusters, HA databases, S3-compatible object storage, disaster recovery, IaC, ArgoCD/Helm GitOps, GitLab CI security gates (SAST, DAST, SCA, VA, k6), and centralized observability & logs.',
        highlights: 'Highlights: HA Kubernetes, DevSecOps CI/CD gates, Infisical, Velero, PMM, Wazuh, k6',
        responsibilities: [
          'Architected, maintained, and performance-tested high-availability Kubernetes clusters.',
          'Automated server provisioning, Linux security hardening, and cross-environment configuration management via IaC (Ansible playbooks).',
          'Built high-availability database clusters, S3-compatible object storage, and disaster recovery.',
          'Implemented declarative GitOps deployment workflows using ArgoCD and Helm charts.',
          'Built standardized GitLab CI pipelines with security and quality gates (SAST, SCA, secret/image scanning, DAST, VA) and automated k6 load testing.',
          'Managed private container registries, hardened base images, and centralized secret management with Infisical.',
          'Deployed centralized observability & logs alongside database performance monitoring.',
          'Handled production network and infrastructure incident response, system recovery, Root Cause Analysis (RCA) reporting, and operational runbooks.',
        ],
        focusLabel: 'Key Focus Areas',
        focusAreas:
          'Kubernetes & Container Platforms, GitOps & Infrastructure as Code (IaC), DevSecOps & Secure CI/CD Pipelines, PostgreSQL HA, Disaster Recovery, Centralized Observability & Security Auditing, Container Registries & Secret Management (Infisical), Object Storage & Backup Solutions, Incident Response & RCA',
      },
      {
        id: 'devops-coord-apik-2026',
        role: 'DevOps Coordinator',
        company: 'PT Apik Media Inovasi',
        period: 'Mar 2026 - Nov 2026',
        summary:
          'Coordinated DevOps and IT operations, standardized technical SOPs, handled Root Cause Analysis (RCA) for production outages, reviewed CI/CD and GitOps pull requests, and automated workflows across virtualization, DNS, and hosting.',
        highlights: 'Highlights: Technical SOPs, RCA, PR/GitOps governance, cross-team automation',
        responsibilities: [
          'Coordinated DevOps engineers and IT operations to keep infrastructure aligned and daily services reliable.',
          'Wrote and standardized technical SOPs covering infrastructure operations, release deployments, maintenance windows, monitoring, backups, and incident response.',
          'Handled Root Cause Analysis (RCA) for production outages, isolating root causes, assessing impact, resolving issues, and setting preventive actions.',
          'Guided DevOps engineers during troubleshooting to speed up fixes, system improvements, and uptime recovery.',
          'Managed redundant, high-availability server and virtualization infrastructure along with DNS, hosting, object storage, VPNs, monitoring, and backup systems.',
          'Automated infrastructure tasks with Ansible and Bash, fixing complex issues across hosting panels, mail servers, MySQL databases, and web apps.',
          'Reviewed and approved CI/CD and GitOps pull requests to enforce deployment standards, config consistency, and release safety.',
        ],
        focusLabel: 'Key Focus Areas',
        focusAreas:
          'DevOps Coordination & Operations, Technical SOP Development, Incident Management & RCA, High-Availability Infrastructure, Infrastructure Automation, System & Network Troubleshooting, Monitoring & Backup Strategy, Server & Virtualization Administration',
      },
      {
        id: 'sysadmin-apik-2021',
        role: 'Network and System Administrator',
        company: 'PT Apik Media Inovasi',
        period: 'Apr 2021 - Mar 2026',
        summary:
          'Managed 45+ Linux servers and 15 Proxmox VE hypervisors with Ceph S3 storage, HA failover, container platforms, hosting panels (cPanel/WHM, aaPanel, EasyPanel), domain & DNS administration (PowerDNS, CoreDNS, BIND9), IP allocation, data center server placement, mail servers, and centralized observability & logs.',
        highlights:
          'Highlights: Linux sysadmin, Proxmox VE, Ceph, hosting, mail & domain admin, IP allocation, DC server placement, Prometheus/Grafana/Loki',
        responsibilities: [
          'Administered production infrastructure across 45+ Linux servers, covering virtualization, domain & DNS administration, hosting, monitoring, backups, VPNs, mail servers, and object storage.',
          'Served as Domain Administrator overseeing domain management, DNS services (PowerDNS, CoreDNS, BIND9), and TLS management.',
          'Handled IP address allocation and data center server placement across production environments.',
          'Maintained 15 Proxmox VE hypervisors along with VMs and storage clusters for core production workloads.',
          'Built and maintained container platforms running internal and production applications.',
          'Configured High Availability (HA), failover, storage replication, and backup/recovery across shared hosting, hypervisors, and storage clusters.',
          'Built full-stack monitoring and logging with Grafana, Prometheus, Loki, Promtail, Node Exporter, SNMP Exporter, and custom exporters.',
          'Managed Ceph storage clusters from deployment and health checks to capacity planning and maintenance.',
          'Automated server provisioning and config management using Ansible, Bash, and Git.',
          'Handled L3 troubleshooting across Linux OS, networking, DNS, mail services, databases, web servers, and virtualization.',
        ],
        focusLabel: 'Key Projects',
        focusAreas:
          'Ceph Object Storage (S3), Automated Backup Infrastructure, Centralized Monitoring & Logging Platform, ASN Lookup Plugin for CoreDNS, Internal Email Marketing Platform, Telegram Bot for Printer Automation, Technical Documentation Platform',
      },
      {
        id: 'neteng-bima-2021',
        role: 'Freelance Network Engineer',
        company: 'Bima Satria',
        period: 'Feb 2021 - Mar 2021',
        summary:
          'Deployed from Jakarta to upgrade multi-site networks across 6 operational sites (Papua New Guinea, Maluku, Surabaya), setting up Palo Alto NGFWs, Extreme Networks switches, enterprise Wi-Fi, and site-to-site VPNs back to HQ.',
        highlights: 'Highlights: Palo Alto NGFW, Extreme Networks, enterprise Wi-Fi, multi-site VPN',
        responsibilities: [
          'Built multi-site network infrastructure across 6 operational sites (Papua New Guinea, Maluku, Surabaya) with site-to-site VPN links to HQ.',
          'Installed and configured Palo Alto Next-Generation Firewalls, Extreme Networks switches, and enterprise Wireless Access Points (WAPs).',
        ],
        proofLabel: 'Read Field Post',
        proofTo: '/blog/multi-site-network-infrastructure',
      },
      {
        id: 'webdev-alqalam-2020',
        role: 'Freelance Web Developer',
        company: 'Al Qalam Foundation',
        period: 'Sep 2020 - Dec 2020',
        summary:
          'Designed full-stack websites in 2020, including custom landing pages, a digital library, and a news portal using WordPress, Laravel, PHP, HTML, CSS, and MySQL.',
        highlights: 'Highlights: Web development, Laravel/PHP, WordPress, MySQL, application-layer troubleshooting',
        responsibilities: [
          'Designed custom landing pages, a digital library, and a news portal using WordPress, Laravel, PHP, HTML, CSS, and MySQL.',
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
        id: 'neteng-ganesha-2017',
        role: 'Network Engineer',
        company: 'PT Ganesha Systems',
        period: 'Aug 2017 - Sep 2020',
        summary:
          'Started in infrastructure installing and configuring Linux servers and networks for 80+ enterprise servers and 15+ branch rollouts, covering rack installation, structured cabling, VLAN routing/switching, and hardware troubleshooting.',
        highlights:
          'Foundation: Linux server setup & config, data center cabling, VLAN routing & switching, enterprise network rollouts',
        responsibilities: [
          'Installed and configured Linux servers and network infrastructure for 80+ enterprise servers, and supported network rollouts across 15+ branch offices.',
          'Handled rack server installation, data center structured cabling, VLAN routing/switching, and network troubleshooting.',
        ],
      },
    ],
  },
  id: {
    layoutTitle: 'Site Reliability Engineer (SRE) - DevSecOps',
    layoutDescription:
      'Pandu Hakam - Site Reliability Engineer (SRE) & DevSecOps dengan pengalaman lebih dari 9 tahun di Linux, Kubernetes, GitOps, observability, dan jaringan.',
    langSwitchAriaLabel: 'Bahasa halaman depan',
    langOptions: {
      en: {short: 'EN', label: 'English (EN)'},
      id: {short: 'ID', label: 'Bahasa Indonesia (ID)'},
    },
    hero: {
      greeting: 'Halo, saya Pandu Hakam',
      subtitle: 'Site Reliability Engineer (SRE) | DevSecOps',
      exportCv: 'Unduh CV (PDF)',
    },
    profileSection: {
      title: 'Profil & Stack Teknis',
      hint: 'Area engineering utama yang dipakai dalam operasional sehari-hari',
      aboutTitle: 'Tentang Saya',
      aboutMeta: 'SRE · DevSecOps · 9+ Tahun Pengalaman',
      aboutParagraphs: [
        'Site Reliability Engineer (SRE) dan spesialis DevSecOps dengan lebih dari 9 tahun pengalaman IT, mencakup jaringan enterprise, administrasi server Linux, virtualisasi, dan platform container.',
        'Saat ini fokus menangani klaster Kubernetes high-availability, database HA, object storage S3-compatible berbasis Ceph, alur deployment GitOps, security gate CI/CD, dan centralized observability.',
      ],
    },
    stackGroups: [
      {
        id: 'systems',
        label: 'Sistem, Virtualisasi & Storage',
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
      },
      {
        id: 'containers',
        label: 'Container & Orkestrasi',
        items: ['Kubernetes', 'Docker', 'Podman', 'MetalLB', 'Longhorn', 'Velero'],
      },
      {
        id: 'cicd',
        label: 'CI/CD, GitOps & Otomasi',
        items: ['GitLab CI', 'GitHub Actions', 'ArgoCD', 'Helm', 'Ansible', 'SAST', 'DAST', 'SCA', 'VA'],
      },
      {
        id: 'networking',
        label: 'Jaringan & DNS',
        items: [
          'Palo Alto Firewall',
          'OPNsense',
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
      },
      {
        id: 'databases',
        label: 'Database',
        items: ['PostgreSQL', 'MySQL', 'MariaDB', 'Percona Database'],
      },
      {
        id: 'observability',
        label: 'Observability',
        items: [
          'Prometheus',
          'VictoriaMetrics',
          'Grafana',
          'OpenSearch',
          'Loki',
          'Promtail',
          'Fluent Bit',
          'Alertmanager',
          'Blackbox Exporter',
          'Node/SNMP Exporter',
          'GitLab CI Exporter',
          'PMM',
          'Logporter',
          'Logrotate',
          'Wazuh',
          'auditd',
          'k6',
        ],
      },
      {
        id: 'hosting',
        label: 'Hosting & Mail Server',
        items: ['cPanel/WHM', 'aaPanel', 'EasyPanel', 'Email Server Administration'],
      },
    ],
    careerSection: {
      title: 'Perjalanan Karier',
      lead:
        'Mulai berkarier di infrastruktur jaringan dan server Linux pada 2017, membangun proyek web di tahun 2020, lalu selama lima tahun mengelola Linux, virtualisasi, storage, hosting, dan monitoring di environment produksi hingga beralih ke koordinator DevOps dan SRE DevSecOps.',
      responsibilitiesButton: 'Detail Kerja',
      defaultFocusLabel: 'Fokus Utama',
    },
    modal: {
      closeAriaLabel: 'Tutup detail pekerjaan',
      responsibilitiesHeading: 'Lingkup Pekerjaan',
      websitesHeading: 'Situs Web',
      closeButton: 'Tutup',
    },
    printCv: {
      role: 'Site Reliability Engineer (SRE) - DevSecOps',
      summaryTitle: 'Ringkasan',
      summaryParagraphs: [
        'Site Reliability Engineer (SRE) dan spesialis DevSecOps dengan lebih dari 9 tahun pengalaman IT, berlatar belakang jaringan enterprise, administrasi server Linux, pengelolaan domain & alokasi IP, operasional data center, pengembangan web, dan DevOps. Berpengalaman dalam debugging jaringan low-level, build pipeline aplikasi, optimasi database, otomasi IaC, penyusunan SOP teknis, dan penanganan insiden.',
        'Saat ini fokus merancang dan mengelola klaster Kubernetes high-availability (HA), database HA, object storage S3-compatible, disaster recovery, IaC, workflow GitOps deklaratif, pipeline CI/CD dengan security gate terintegrasi, failover otomatis, centralized observability & logs, dan Root Cause Analysis (RCA).',
      ],
      experienceTitle: 'Pengalaman Kerja',
      websitesLabel: 'Situs Web',
      educationTitle: 'Pendidikan',
      university: 'Universitas Indraprasta, Jakarta',
      educationPeriod: 'Agu 2020 - Sep 2024',
      degree: 'Sarjana Teknik Informatika - IPK: 3.61 / 4.00',
      skillsTitle: 'Keahlian Teknis',
    },
    careerSteps: [
      {
        id: 'sre-gov-2026',
        role: 'Site Reliability Engineer - DevSecOps',
        company: 'Instansi Pemerintah',
        period: 'Jul 2026 - Sekarang',
        summary:
          'Merancang klaster Kubernetes HA, database HA, object storage S3-compatible, disaster recovery, IaC, GitOps dengan ArgoCD/Helm, security gate GitLab CI (SAST, DAST, SCA, VA, k6), serta centralized observability & logs.',
        highlights: 'Highlight: Kubernetes HA, security gate CI/CD DevSecOps, Infisical, Velero, PMM, Wazuh, k6',
        responsibilities: [
          'Merancang, mengelola, dan menguji performa klaster Kubernetes high-availability.',
          'Mengotomatiskan provisioning server, security hardening Linux, dan manajemen konfigurasi lintas environment menggunakan IaC (playbook Ansible).',
          'Membangun klaster database high-availability, object storage S3-compatible, serta sistem disaster recovery.',
          'Menerapkan alur deployment GitOps deklaratif dengan ArgoCD dan Helm chart.',
          'Membangun pipeline GitLab CI terstandar dengan security & quality gate (SAST, SCA, secret/image scanning, DAST, VA) serta load testing otomatis pakai k6.',
          'Mengelola private container registry, katalog hardened base image, serta centralized secret management dengan Infisical.',
          'Menyiapkan centralized observability & logs untuk metrik, agregasi log, dan monitoring performa database.',
          'Menangani insiden jaringan dan infrastruktur produksi, recovery sistem, penyusunan laporan Root Cause Analysis (RCA), serta runbook operasional.',
        ],
        focusLabel: 'Fokus Utama',
        focusAreas:
          'Platform Kubernetes & Container, GitOps & Infrastructure as Code (IaC), DevSecOps & Pipeline CI/CD Aman, PostgreSQL HA, Disaster Recovery, Centralized Observability & Audit Keamanan, Container Registry & Secret Management (Infisical), Object Storage & Solusi Backup, Respons Insiden & RCA',
      },
      {
        id: 'devops-coord-apik-2026',
        role: 'DevOps Coordinator',
        company: 'PT Apik Media Inovasi',
        period: 'Mar 2026 - Nov 2026',
        summary:
          'Mengkoordinasikan tim DevOps dan operasional IT, menstandarkan SOP teknis, menangani Root Cause Analysis (RCA) untuk gangguan produksi, me-review pull request CI/CD dan GitOps, serta mengotomatiskan workflow virtualisasi, DNS, dan hosting.',
        highlights: 'Highlight: SOP teknis, RCA, tata kelola PR/GitOps, otomasi lintas tim',
        responsibilities: [
          'Mengkoordinasikan tim DevOps dan operasional IT agar infrastruktur tetap selaras dan layanan harian berjalan stabil.',
          'Menyusun dan menstandarkan SOP teknis untuk operasional infrastruktur, rilis deployment, jadwal maintenance, monitoring, backup, dan penanganan insiden.',
          'Menangani Root Cause Analysis (RCA) saat terjadi gangguan produksi, mencari akar masalah, menghitung dampak, mengeksekusi perbaikan, dan menetapkan langkah pencegahan.',
          'Membantu dan mengarahkan tim DevOps saat troubleshooting agar perbaikan, peningkatan sistem, dan pemulihan uptime berjalan lebih cepat.',
          'Mengelola infrastruktur server dan virtualisasi yang redundan dan high-availability, beserta DNS, hosting, object storage, VPN, monitoring, dan sistem backup.',
          'Membuat skrip otomasi infrastruktur dengan Ansible dan Bash, serta menangani masalah kompleks pada panel hosting, mail server, database MySQL, dan aplikasi web.',
          'Me-review dan menyetujui pull request CI/CD serta alur GitOps untuk menjaga standar deployment, konsistensi konfigurasi, dan keamanan rilis.',
        ],
        focusLabel: 'Fokus Utama',
        focusAreas:
          'Koordinasi & Operasional DevOps, Penyusunan SOP Teknis, Manajemen Insiden & RCA, Infrastruktur High-Availability, Otomasi Infrastruktur, Troubleshooting Sistem & Jaringan, Strategi Monitoring & Backup, Administrasi Server & Virtualisasi',
      },
      {
        id: 'sysadmin-apik-2021',
        role: 'Network and System Administrator',
        company: 'PT Apik Media Inovasi',
        period: 'Apr 2021 - Mar 2026',
        summary:
          'Mengelola 45+ server Linux dan 15 hypervisor Proxmox VE dengan storage Ceph S3, failover HA, platform container, panel hosting (cPanel/WHM, aaPanel, EasyPanel), administrasi domain & DNS (PowerDNS, CoreDNS, BIND9), alokasi IP, penempatan server data center, mail server, serta centralized observability & logs.',
        highlights:
          'Highlight: Sysadmin Linux, Proxmox VE, Ceph, admin hosting, mail & domain, alokasi IP, penempatan server DC, Prometheus/Grafana/Loki',
        responsibilities: [
          'Mengelola infrastruktur produksi berisi 45+ server Linux, mencakup virtualisasi, administrasi domain & DNS, sistem hosting, monitoring, backup, VPN enterprise, mail server, dan object storage.',
          'Berperan sebagai Domain Administrator untuk pengelolaan domain, layanan DNS (PowerDNS, CoreDNS, BIND9), dan pengelolaan TLS.',
          'Menangani alokasi IP dan penempatan server di data center untuk lingkungan produksi.',
          'Memelihara 15 hypervisor Proxmox VE beserta VM dan klaster storage untuk beban kerja produksi utama.',
          'Membangun dan merawat platform container untuk menjalankan berbagai aplikasi internal maupun produksi.',
          'Mengonfigurasi High Availability (HA), failover, replikasi storage, serta backup & recovery pada shared hosting, hypervisor, dan klaster storage.',
          'Membangun stack monitoring dan logging dengan Grafana, Prometheus, Loki, Promtail, Node Exporter, SNMP Exporter, dan exporter telemetri kustom.',
          'Mengelola klaster storage Ceph mulai dari deployment, pemantauan kondisi klaster, capacity planning, hingga maintenance.',
          'Mengotomatiskan provisioning server dan manajemen konfigurasi menggunakan Ansible, Bash scripting, dan Git.',
          'Menangani troubleshooting level L3 untuk masalah pada Linux OS, jaringan, DNS, layanan email, database, web server, dan virtualisasi.',
        ],
        focusLabel: 'Proyek Utama',
        focusAreas:
          'Ceph Object Storage (S3), Infrastruktur Backup Otomatis, Centralized Monitoring & Logging Platform, Plugin ASN Lookup untuk CoreDNS, Platform Email Marketing Internal, Bot Telegram untuk Otomasi Printer, Platform Dokumentasi Teknis',
      },
      {
        id: 'neteng-bima-2021',
        role: 'Freelance Network Engineer',
        company: 'Bima Satria',
        period: 'Feb 2021 - Mar 2021',
        summary:
          'Berangkat dari Jakarta untuk meng-upgrade jaringan di 6 site operasional (Papua Nugini, Maluku, Surabaya), memasang Palo Alto NGFW, switch Extreme Networks, Wi-Fi enterprise, dan VPN site-to-site ke kantor pusat.',
        highlights: 'Highlight: Palo Alto NGFW, Extreme Networks, Wi-Fi enterprise, VPN multi-lokasi',
        responsibilities: [
          'Membangun infrastruktur jaringan multi-lokasi di 6 site operasional (Papua Nugini, Maluku, Surabaya) beserta koneksi VPN site-to-site ke kantor pusat.',
          'Memasang dan mengonfigurasi Palo Alto Next-Generation Firewall, switch Extreme Networks, dan Wireless Access Point (WAP) enterprise.',
        ],
        proofLabel: 'Baca Catatan Lapangan',
        proofTo: '/blog/multi-site-network-infrastructure',
      },
      {
        id: 'webdev-alqalam-2020',
        role: 'Freelance Web Developer',
        company: 'Al Qalam Foundation',
        period: 'Sep 2020 - Des 2020',
        summary:
          'Merancang website full-stack pada 2020, meliputi landing page kustom, perpustakaan digital, dan portal berita menggunakan WordPress, Laravel, PHP, HTML, CSS, dan MySQL.',
        highlights: 'Highlight: Pengembangan web, Laravel/PHP, WordPress, MySQL, troubleshooting level aplikasi',
        responsibilities: [
          'Merancang landing page kustom, perpustakaan digital, dan portal berita menggunakan WordPress, Laravel, PHP, HTML, CSS, dan MySQL.',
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
        id: 'neteng-ganesha-2017',
        role: 'Network Engineer',
        company: 'PT Ganesha Systems',
        period: 'Agu 2017 - Sep 2020',
        summary:
          'Memulai karier di infrastruktur dengan melakukan instalasi serta konfigurasi server Linux dan jaringan untuk 80+ server enterprise serta rollout 15+ cabang, meliputi instalasi rak, cabling terstruktur, routing/switching VLAN, dan troubleshooting perangkat.',
        highlights:
          'Fondasi: Instalasi & konfigurasi server Linux, cabling data center, routing & switching VLAN, rollout jaringan enterprise',
        responsibilities: [
          'Melakukan instalasi dan konfigurasi server Linux beserta jaringan untuk 80+ server enterprise, serta mendukung rollout jaringan di 15+ kantor cabang.',
          'Menangani instalasi server di rak, cabling terstruktur data center, routing/switching VLAN, dan troubleshooting jaringan.',
        ],
      },
    ],
  },
};
