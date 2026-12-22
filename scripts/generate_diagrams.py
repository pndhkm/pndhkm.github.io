#!/usr/bin/env python3
"""Generate all 11 dual-theme SVG diagram pairs in static/img/ and validate geometry."""
import os
import re
import sys
import xml.etree.ElementTree as ET

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
IMG = os.path.join(ROOT, "static", "img")
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from diagrams_gitops import (
    render_arch_and_flow,
    render_branching_matrix,
    render_cicd_flow,
    render_topology_flow,
)
from diagrams_kubernetes import (
    render_argocd_app_of_apps,
    render_argocd_gitops_flow,
    render_k8s_architecture,
    render_longhorn_flow,
    render_metallb_flow,
    render_study_case_stack,
    render_study_case_topology,
)
from diagrams_monitoring import (
    render_auditd_flow,
    render_federation_flow,
    render_federation_why,
    render_fluent_bit_flow,
    render_logrotate_flow,
    render_monitoring_arch,
    render_pmm_client_flow,
)

DIAGRAMS = {
    "automations/gitops-ci-pipeline/architecture-and-flow": render_arch_and_flow,
    "automations/gitops-ci-pipeline/branching-and-tagging-matrix": render_branching_matrix,
    "labs/devsecops/topology-flow": render_topology_flow,
    "labs/devsecops/cicd-flow": render_cicd_flow,
    "labs/devsecops/argocd-app-of-apps": render_argocd_app_of_apps,
    "labs/devsecops/metallb-traefik-flow": render_metallb_flow,
    "labs/devsecops/longhorn-csi-flow": render_longhorn_flow,
    "kubernetes/architecture": render_k8s_architecture,
    "kubernetes/study-case-topology": render_study_case_topology,
    "kubernetes/study-case-stack": render_study_case_stack,
    "kubernetes/argocd-gitops-flow": render_argocd_gitops_flow,
    "monitoring-stack/pmm-opensearch-prometheus/architecture": render_monitoring_arch,
    "monitoring-stack/pmm-opensearch-prometheus/pmm-client-flow": render_pmm_client_flow,
    "monitoring-stack/pmm-opensearch-prometheus/auditd-flow": render_auditd_flow,
    "monitoring-stack/pmm-opensearch-prometheus/fluent-bit-flow": render_fluent_bit_flow,
    "monitoring-stack/pmm-opensearch-prometheus/logrotate-flow": render_logrotate_flow,
    "monitoring-stack/pmm-opensearch-prometheus/federation-flow": render_federation_flow,
    "monitoring-stack/pmm-opensearch-prometheus/federation-why": render_federation_why,
}


def validate_svg(path):
    root = ET.parse(path).getroot()
    rects, texts, segs = [], [], []
    for el in root.iter():
        tag = el.tag.split("}")[-1]
        if tag == "rect":
            w, h = float(el.attrib.get("width", 0)), float(el.attrib.get("height", 0))
            if w < 1000:
                rects.append((float(el.attrib["x"]), float(el.attrib["y"]), w, h))
        elif tag == "text":
            x, y = float(el.attrib["x"]), float(el.attrib["y"])
            fs = float(el.attrib.get("font-size", 12))
            s = el.text or ""
            anchor = el.attrib.get("text-anchor", "start")
            est_w = len(s) * fs * 0.56
            if anchor == "middle":
                x0, x1 = x - est_w / 2, x + est_w / 2
            elif anchor == "end":
                x0, x1 = x - est_w, x
            else:
                x0, x1 = x, x + est_w
            texts.append((x0, y - fs, x1, y + 3, s))
            if re.search(r":\d{2,5}", s):
                raise AssertionError(f"{path}: port found in text {s!r}")
            if re.search(r"\b\d{1,3}(?:\.\d{1,3}){3}\b", s):
                raise AssertionError(f"{path}: IP found in text {s!r}")
        elif tag == "path" and el.attrib.get("class") == "flow":
            d = el.attrib["d"]
            tokens = re.findall(r"[MVH]|-?\d+(?:\.\d+)?", d)
            cx = cy = 0.0
            i = 0
            while i < len(tokens):
                cmd = tokens[i]
                i += 1
                if cmd == "M":
                    cx, cy = float(tokens[i]), float(tokens[i + 1])
                    i += 2
                elif cmd == "V":
                    ny = float(tokens[i])
                    i += 1
                    segs.append(("V", cx, min(cy, ny), max(cy, ny), el.attrib["id"]))
                    cy = ny
                elif cmd == "H":
                    nx = float(tokens[i])
                    i += 1
                    segs.append(("H", cy, min(cx, nx), max(cx, nx), el.attrib["id"]))
                    cx = nx

    issues = []
    for x0, y0, x1, y1, s in texts:
        enc = [r for r in rects if r[0] <= x0 + 2 and r[1] <= y0 + 2 and r[0] + r[2] >= x1 - 2 and r[1] + r[3] >= y1 - 2]
        hit = [r for r in rects if not (x1 <= r[0] or x0 >= r[0] + r[2] or y1 <= r[1] or y0 >= r[1] + r[3])]
        if hit and not enc:
            issues.append(f"BOX_OVERLAP: {s!r} ({x0:.1f}..{x1:.1f}, {y0:.1f}..{y1:.1f})")
    for i in range(len(texts)):
        for j in range(i + 1, len(texts)):
            a, b = texts[i], texts[j]
            if not (a[2] <= b[0] or a[0] >= b[2] or a[3] <= b[1] or a[1] >= b[3]):
                issues.append(f"TEXT_OVERLAP: {a[4]!r} <-> {b[4]!r}")
    for s1 in segs:
        for s2 in segs:
            if s1[0] == "V" and s2[0] == "H" and s1[4] != s2[4]:
                if s2[2] < s1[1] < s2[3] and s1[2] < s2[1] < s1[3]:
                    issues.append(f"LINE_CROSSING: {s1[4]} x {s2[4]} at ({s1[1]}, {s2[1]})")
    for s in segs:
        for x0, y0, x1, y1, txt in texts:
            if s[0] == "V":
                if x0 < s[1] < x1 and not (y1 <= s[2] or y0 >= s[3]):
                    issues.append(f"LINE_HITS_TEXT: {s[4]} hits {txt!r}")
            else:
                if y0 < s[1] < y1 and not (x1 <= s[2] or x0 >= s[3]):
                    issues.append(f"LINE_HITS_TEXT: {s[4]} hits {txt!r}")
    return issues


if __name__ == "__main__":
    total_issues = 0
    for rel, fn in DIAGRAMS.items():
        for mode in ("light", "dark"):
            out_path = os.path.join(IMG, f"{rel}-{mode}.svg")
            os.makedirs(os.path.dirname(out_path), exist_ok=True)
            with open(out_path, "w") as f:
                f.write(fn(mode))
            if mode == "light":
                issues = validate_svg(out_path)
                total_issues += len(issues)
                status = "OK" if not issues else f"ISSUES({len(issues)}): {issues}"
                print(f"{rel}: {status}")
            else:
                ET.parse(out_path)
    print(f"Done. Generated {len(DIAGRAMS) * 2} SVGs. Total geometric issues: {total_issues}")
    if total_issues:
        sys.exit(1)
