import json
import base64
from collections import Counter
from github import Auth, Github, InputGitTreeElement
from datetime import datetime
from typing import List, Dict

from src.gemini_utils import SESSION_TRACKER
from src.logger import log_event

class RepositoryController:
    def __init__(self, access_token: str, repository_identifier: str):
        auth = Auth.Token(access_token) if access_token else None
        self.github_client = Github(auth=auth, retry=2, timeout=15)
        self.repository = self.github_client.get_repo(repository_identifier)
        # Target canonical trunk ('master') for all PRs and base for short-lived bot branches
        self.default_branch_name = "master"

    def _create_feature_branch(self, branch_name: str) -> None:
        base_branch = self.repository.get_branch(self.default_branch_name)
        self.repository.create_git_ref(ref=f"refs/heads/{branch_name}", sha=base_branch.commit.sha)

    def get_file_from_branch(self, file_path: str, branch_name: str) -> str:
        try:
            file_meta = self.repository.get_contents(file_path, ref=branch_name)
            return base64.b64decode(file_meta.content).decode("utf-8")
        except Exception as e:
            print(f"[WARN] Failed to get file '{file_path}' from branch '{branch_name}': {str(e)[:100]}")
            return ""

    def apply_historical_chunk(self, updates: dict, next_since: str) -> None:
        branch_name = "bot/historical-accumulator"
        try:
            self.repository.get_branch(branch_name)
        except Exception as e:
            print(f"[WARN] Branch '{branch_name}' not found, creating: {str(e)[:100]}")
            self._create_feature_branch(branch_name)

        for file_path, content in updates.items():
            try:
                try:
                    file_meta = self.repository.get_contents(file_path, ref=branch_name)
                    self.repository.update_file(
                        path=file_path, message=f"chore(historical): chunk sync since {next_since}",
                        content=content, sha=file_meta.sha, branch=branch_name
                    )
                except Exception as e:
                    if "404" in str(e):
                        self.repository.create_file(
                            path=file_path, message=f"chore(historical): init {file_path}",
                            content=content, branch=branch_name
                        )
            except Exception as e:
                print(f"Error in historical chunk for {file_path}: {e}")

    def _commit_updates_atomically(self, branch_name: str, updates: dict, commit_message: str) -> bool:
        """Apply all file additions, updates, and deletions in a single Git Data API commit."""
        try:
            git_ref = self.repository.get_git_ref(f"heads/{branch_name}")
            parent_commit = self.repository.get_git_commit(git_ref.object.sha)
            base_tree = parent_commit.tree

            existing_paths = set()
            if any(v is None for v in updates.values()):
                tree_listing = self.repository.get_git_tree(base_tree.sha, recursive=True)
                existing_paths = {item.path for item in tree_listing.tree if item.type == "blob"}

            tree_elements = []
            for file_path, content in updates.items():
                if content is None:
                    if file_path in existing_paths:
                        tree_elements.append(
                            InputGitTreeElement(path=file_path, mode="100644", type="blob", sha=None)
                        )
                    continue
                blob = self.repository.create_git_blob(content, "utf-8")
                tree_elements.append(
                    InputGitTreeElement(path=file_path, mode="100644", type="blob", sha=blob.sha)
                )

            if not tree_elements:
                return True

            new_tree = self.repository.create_git_tree(tree_elements, base_tree=base_tree)
            new_commit = self.repository.create_git_commit(commit_message, new_tree, [parent_commit])
            git_ref.edit(sha=new_commit.sha)
            log_event(f"[+] Committed {len(tree_elements)} file(s) atomically to '{branch_name}' ({new_commit.sha[:12]}).")
            return True
        except Exception as e:
            log_event(f"[WARN] Atomic commit failed, falling back to per-file commits: {str(e)[:120]}")
            return False

    def _build_concise_safety_comment(self, safety_report: str) -> str:
        """Write full safety report to disk when huge and return a single concise PR comment."""
        report_file = "safety_audit_report.md"
        try:
            with open(report_file, "w", encoding="utf-8") as f:
                f.write(safety_report)
        except Exception as e:
            log_event(f"[WARN] Failed writing '{report_file}': {str(e)[:100]}")

        sections = []
        warning_count = 0
        capture = None
        for line in safety_report.splitlines():
            if line.startswith("### "):
                if any(
                    hdr in line
                    for hdr in (
                        "High-Value Pending Reviews",
                        "License & Compliance Dashboard",
                        "Critical Failures",
                    )
                ):
                    capture = line
                    sections.append(line)
                elif "Warnings & Recommendations" in line:
                    capture = None
                else:
                    capture = None
                continue
            if capture is not None:
                sections.append(line)
            elif line.startswith("- "):
                warning_count += 1

        summary = "## 🛡️ Safety & Mandate Audit (Summary)\n\n"
        if sections:
            summary += "\n".join(sections).strip() + "\n\n"
        if warning_count:
            summary += f"- **🟡 Warnings & Recommendations**: {warning_count} item(s) omitted for brevity.\n"
        summary += f"\n> Full report saved as workflow artifact `{report_file}`.\n"
        if len(summary) > 59000:
            summary = summary[:58500] + f"\n\n... *(truncated; see workflow artifact `{report_file}`)*\n"
        return summary

    def apply_multi_file_changes(self, updates: dict, metrics: dict, safety_report: str = "") -> str:
        import os
        timestamp_slug = datetime.now().strftime("%Y%m%d-%H%M")
        run_id = os.environ.get("GITHUB_RUN_ID")
        if run_id:
            branch_name = f"bot/knowledge-update-run-{run_id}"
        else:
            branch_name = f"bot/knowledge-update-{timestamp_slug}"
        
        try:
            self._create_feature_branch(branch_name)
        except Exception as e:
            log_event(f"[WARN] Branch creation failed, retrying with unique suffix: {str(e)[:100]}")
            if run_id:
                branch_name = f"bot/knowledge-update-run-{run_id}-{id(updates)}"
            else:
                branch_name = f"bot/knowledge-update-{timestamp_slug}-{id(updates)}"
            self._create_feature_branch(branch_name)

        if not updates:
            updates["src/memory/last_audit_run.json"] = json.dumps({
                "timestamp": metrics.get("end_date"),
                "total_extracted": metrics.get("total_extracted"),
                "status": "Audit Only"
            }, indent=2)

        atomic_msg = f"chore(curation): apply {len(updates)} knowledge update(s) [{timestamp_slug}]"
        if not self._commit_updates_atomically(branch_name, updates, atomic_msg):
            for file_path, content in updates.items():
                if content is None:
                    try:
                        file_meta = self.repository.get_contents(file_path, ref=branch_name)
                        self.repository.delete_file(file_path, f"chore: remove {file_path}", file_meta.sha, branch=branch_name)
                    except Exception as e:
                        log_event(f"[WARN] Failed deleting {file_path} on '{branch_name}': {str(e)[:100]}")
                    continue

                try:
                    commit_signature = f"chore: update {file_path} [{timestamp_slug}]"
                    try:
                        file_meta = self.repository.get_contents(file_path, ref=branch_name)
                        self.repository.update_file(
                            path=file_path, message=commit_signature, content=content,
                            sha=file_meta.sha, branch=branch_name
                        )
                    except Exception as e:
                        if "404" in str(e):
                            self.repository.create_file(
                                path=file_path, message=f"chore: create {file_path}",
                                content=content, branch=branch_name
                            )
                        else:
                            log_event(f"[WARN] Failed updating {file_path} on '{branch_name}': {str(e)[:100]}")
                except Exception as e:
                    log_event(f"[WARN] Error processing {file_path}: {str(e)[:100]}")

        # --- REPORT CONSTRUCTION ---
        full_report = metrics.get('full_report', [])
        sorted_report = sorted(full_report, key=lambda x: 0 if x['status'] == 'INCLUDED' else (1 if x['status'] == 'DUPLICATE' else 2))
        
        counts = {"INCLUDED": 0, "DUPLICATE": 0, "FILTERED": 0}
        source_counts = {}
        all_rows = []
        
        header_table = "| # | Status | Score | Lang | Type | Date | Source | Reason | URL |\n| :--- | :--- | :---: | :---: | :--- | :---: | :--- | :--- | :--- |\n"
        
        for idx, item in enumerate(sorted_report, 1):
            status_emoji = {"INCLUDED": "✅", "DUPLICATE": "👯", "FILTERED": "🛡️"}.get(item['status'], "❓")
            date_str = str(item.get('post_date', 'N/A'))[:10] if item.get('post_date') else 'N/A'
            score = item.get('impact_score', 'N/A')
            lang = item.get('language', 'N/A')[:2].upper() if item.get('language') else 'EN'
            res_type = item.get('type', 'Ref')
            
            row = f"| {idx} | {status_emoji} {item['status']} | {score} | {lang} | {res_type} | {date_str} | {item.get('source', 'N/A')} | {item['reason']} | {item['url']} |\n"
            all_rows.append(row)
            
            counts[item['status']] = counts.get(item['status'], 0) + 1
            src = item.get('source', 'Unknown')
            source_counts[src] = source_counts.get(src, 0) + 1

        # AI Intel and Mermaid
        ai_intel = SESSION_TRACKER.get_intelligence_report()
        source_md = "#### 📊 Source Distribution\n| Source | Count |\n| :--- | :---: |\n"
        for src, count in sorted(source_counts.items(), key=lambda x: x[1], reverse=True):
            source_md += f"| {src} | {count} |\n"

        mermaid = f"### 📊 Decision Metrics\n<details><summary>📊 Ver Gráfico de Decisión</summary>\n\n```mermaid\npie title Agentic Decision Distribution\n    \"Accepted\" : {counts['INCLUDED']}\n    \"Duplicates\" : {counts['DUPLICATE']}\n    \"Filtered\" : {counts['FILTERED']}\n```\n\n</details>\n"
        
        # Build PR Body (With Safety Guard Splitting)
        safety_failed = (
            "<!-- SAFETY_GUARD_STATUS: FAIL -->" in (safety_report or "")
            or "Platinum Safety & Mandate Audit: ❌ FAILED" in (safety_report or "")
        )
        safety_marker = "<!-- SAFETY_GUARD_STATUS: FAIL -->" if safety_failed else "<!-- SAFETY_GUARD_STATUS: PASS -->"
        pr_body = (
            f"{safety_marker}\n"
            f"## 💎 Knowledge Update: {datetime.now().strftime('%d %b %Y')}\n\n"
            f"Processed **{metrics.get('total_extracted', 0)}** links.\n\n"
        )
        
        # If safety_report is huge, move it to its own comment
        safety_in_body = True
        if len(safety_report) > 30000:
            pr_body += "⚠️ **Detailed Safety Audit moved to comments due to scale.**\n\n"
            safety_in_body = False
        else:
            pr_body += f"{safety_report}\n\n"
            
        # Extract All Accepted Gems
        accepted_items = [item for item in sorted_report if item['status'] == 'INCLUDED']
        accepted_items.sort(key=lambda x: int(x.get('impact_score', 0)) if str(x.get('impact_score', '0')).isdigit() else 0, reverse=True)
        
        gems_md = "### 🏆 Accepted Resources\n"
        if accepted_items:
            for item in accepted_items:
                score = item.get('impact_score', 'N/A')
                title = str(item.get('title', 'Unknown')).replace("\n", " ").strip()[:80]
                gems_md += f"- **[{score}]** [{title}]({item['url']})\n"
        else:
            gems_md += "*No new resources accepted in this run.*\n"
            
        pr_body += f"{ai_intel}\n\n{mermaid}\n{source_md}\n{gems_md}\n---\n**Audit Matrix and Logs follow in successive comments.**\n"

        try:
            pr = self.repository.create_pull(
                title=f"💎 Knowledge Update & Optimization: {datetime.now().strftime('%d %b %Y')}",
                body=pr_body[:65000],
                head=branch_name,
                base=self.default_branch_name
            )
        except Exception as e:
            if "pull request already exists" in str(e).lower() or "422" in str(e):
                print(f"[INFO] Pull request already exists for branch {branch_name}. Fetching existing one...")
                pulls = self.repository.get_pulls(state='open', head=f"{self.repository.owner.login}:{branch_name}")
                if pulls.totalCount > 0:
                    pr = pulls[0]
                    pr.edit(body=pr_body[:65000])
                else:
                    raise e
            else:
                raise e

        # 1. Safety Report (single concise summary comment when huge; full report written to artifact)
        if not safety_in_body:
            pr.create_issue_comment(self._build_concise_safety_comment(safety_report))

        # 2. X.com Extraction Audit Trail
        x_audit = metrics.get('x_audit', [])
        if x_audit:
            log_header = "### 📜 Extraction Audit Trail\n*Detailed logs of social and RSS discovery attempts.*\n\n"
            current_log = log_header
            for entry in x_audit:
                if len(current_log) + len(entry) > 60000:
                    pr.create_issue_comment(current_log)
                    current_log = log_header + entry + "\n"
                else:
                    current_log += entry + "\n"
            pr.create_issue_comment(current_log)

        # 3. Write full Audit Matrix to artifact file & post ONE concise summary comment
        matrix_artifact = "audit_matrix_report.md"
        try:
            with open(matrix_artifact, "w", encoding="utf-8") as f:
                f.write(f"# Audit Matrix ({len(all_rows)} rows)\n\n")
                f.write(header_table)
                f.writelines(all_rows)
        except Exception as e:
            log_event(f"[WARN] Failed writing '{matrix_artifact}': {str(e)[:100]}")

        reason_counts = Counter(
            str(item.get("reason", "Unknown")).strip() or "Unknown"
            for item in sorted_report
            if item.get("status") != "INCLUDED"
        )
        top_reasons_md = ""
        if reason_counts:
            top_reasons_md = "#### Top Filter / Duplicate Reasons\n| Reason | Count |\n| :--- | :---: |\n"
            for r_txt, r_cnt in reason_counts.most_common(10):
                top_reasons_md += f"| {r_txt} | {r_cnt} |\n"
            top_reasons_md += "\n"

        max_sample_rows = 50
        sample_indices = [
            i for i, item in enumerate(sorted_report) if item.get("status") == "INCLUDED"
        ]
        if len(sample_indices) < max_sample_rows:
            notable = [
                i
                for i, item in enumerate(sorted_report)
                if item.get("status") != "INCLUDED"
                and any(
                    kw in str(item.get("reason", "")).lower()
                    for kw in ("resurrect", "hijack", "parked", "generic_redirect", "soft_404", "404", "410", "spam")
                )
            ]
            for i in notable:
                if i not in sample_indices:
                    sample_indices.append(i)
                if len(sample_indices) >= max_sample_rows:
                    break
        if len(sample_indices) < max_sample_rows:
            seen_idx = set(sample_indices)
            for i in range(len(all_rows)):
                if i not in seen_idx:
                    sample_indices.append(i)
                if len(sample_indices) >= max_sample_rows:
                    break
        sample_rows_md = "".join(all_rows[i] for i in sorted(sample_indices[:max_sample_rows]))

        artifact_note = (
            f"\n> Showing **{min(len(all_rows), max_sample_rows)}** of **{len(all_rows)}** rows. "
            f"Download the full matrix from workflow artifact `{matrix_artifact}`.\n"
            if len(all_rows) > max_sample_rows
            else ""
        )
        summary_comment = (
            "### 📋 Audit Matrix Summary\n\n"
            f"| Metric | Count |\n| :--- | :---: |\n"
            f"| ✅ INCLUDED | {counts.get('INCLUDED', 0)} |\n"
            f"| 👯 DUPLICATE | {counts.get('DUPLICATE', 0)} |\n"
            f"| 🛡️ FILTERED | {counts.get('FILTERED', 0)} |\n"
            f"| **Total Rows** | **{len(all_rows)}** |\n\n"
            f"{top_reasons_md}"
            f"<details><summary>📋 Expand sample rows ({min(len(all_rows), max_sample_rows)}/{len(all_rows)})</summary>\n\n"
            f"{header_table}{sample_rows_md}\n</details>\n"
            f"{artifact_note}"
        )
        pr.create_issue_comment(summary_comment[:64000])

        return pr.html_url
