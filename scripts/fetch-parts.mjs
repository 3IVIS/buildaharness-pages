// Writes parts-data.json: every shared part in the Build A Harness catalogue, for the /parts page.
//
//   node scripts/fetch-parts.mjs
//
// Source: packages/nodes/parts.json in the product repo (main). A part counts as "released" when it is also in
// the catalogue at the tag of the latest published @buildaharness/runtime (runtime-v<version>).
// On failure the existing file is left untouched and the script exits non-zero.
import fs from 'fs';

const OUT = 'parts-data.json';
const RAW = 'https://raw.githubusercontent.com/3IVIS/buildaharness';
const MANIFEST = 'packages/nodes/parts.json';

async function getJson(url) {
  const res = await fetch(url, { headers: { 'User-Agent': 'buildaharness-site-parts' } });
  if (!res.ok) throw new Error(`${url} -> HTTP ${res.status}`);
  return res.json();
}

// First match wins. Groups are for browsing only; the catalogue itself has no categories.
const GROUPS = [
  ['Approvals, undo and safety', /^(approval|batch_confirmation|change_log|chat_staged|chat_undo|pending_resolution|undo_requests|file_changes|tool_gate|tool_effect|tool_control|consent_gate|file_consent|wrap_untrusted|url_provenance|network_containment|pinned_fetch|pattern_|mail_rule_gate|capped_client|session_spend|tool_staging|log_redaction|error_classes|failure_hint|workspace_path|git_exclude|shell_|file_move|report_file)/],
  ['Memory, records and storage', /^(fact_memory|keyed_|record_|quoted_records|versioned_format|id_migration|session_store|file_app_stores|file_settings|memory_|transcript_index|store_capture|capture_turn|jsonl_log|activity_log|json_config|settings_store|settings_save|settings_table|setting_|text_store|documents|job$)/],
  ['Email', /^(mail_|mailbox_|resend_transport)/],
  ['Writing and sources', /^(text_|article_|claim_|answer_|source_|write_|comment_ops|markdown_outline|idea_list|issue_batches|link_graph|impact_|grounded_sketch|page_to_article|brief_profile|style_profile|streaming_json|repo_|fill_empty|reply_grounding|version_change|versions$|anchored_|section_changes|own_connection|connection_sharing|design_menus|quoted)/],
  ['Agent loop, plans and judgement', /^(tool_|harness_|turn_|reply_audit|intent_classifier|steering|loop_|plan_|plans$|goal_|ask_|judge|keyword_pick|instruction_fragments|build_model_input|model_client|parse_model_json|call_support|advisor_|layer_|map_list|procedure_|proposal_|scripted_|injected_failure|work_progress|resolve_flow|chat_|session_|terminal_turn|user_urls|process_plan|sample_plan|name_list|task_list)/],
  ['Command line, app shell and setup', /^(cli_|command_|app_|assistant_|first_run|doctor|self_update|node_|claude_cli|provider_setup|settings_|features|mode_flag|family_switches|execution_mode|env_flags|startup_checks|startup|sample_mode|proxy_web|web_|reminder_|tool_server|startup)/],
  ['Screens and view logic', /^(view_|list_view|gesture_log|input_editor|panel_views|search_panel|terminal_|responsive_layout|ui_prefs|plan_viewer|text_edit|text_decor|text_select|memory_panel|settings_view|settings_form|settings_env)/],
];
const group = (id) => (GROUPS.find(([, re]) => re.test(id)) || ['Other building blocks'])[0];

const slim = (p) => {
  const id = p.id.replace(/^parts\./, '');
  const impl = p.implementation || {};
  return {
    id,
    group: group(id),
    description: p.description,
    role: p.role,
    import: impl.import,
    exports: (impl.exports || []).slice(0, 6),
    effect: p.effects?.level ?? 'none',
    approval: p.approval ?? 'none',
    modelCalls: String(p.modelCalls ?? '0'),
  };
};

const { version } = await getJson('https://registry.npmjs.org/@buildaharness/runtime/latest');
const current = (await getJson(`${RAW}/main/${MANIFEST}`)).parts;
const released = new Set((await getJson(`${RAW}/runtime-v${version}/${MANIFEST}`)).parts.map((p) => p.id));

const parts = current.map((p) => ({ ...slim(p), released: released.has(p.id) })).sort((a, b) => a.id.localeCompare(b.id));
const next = { count: parts.length, released: parts.filter((p) => p.released).length, runtimeVersion: version, parts };

let prev = {};
try { prev = JSON.parse(fs.readFileSync(OUT, 'utf8')); } catch {}
const { fetchedAt, ...prevBody } = prev;
if (JSON.stringify(prevBody) === JSON.stringify(next)) {
  console.log(`parts unchanged: ${next.count} (${next.released} released in runtime ${version})`);
} else {
  fs.writeFileSync(OUT, JSON.stringify({ fetchedAt: new Date().toISOString(), ...next }) + '\n');
  console.log(`parts updated: ${next.count} (${next.released} released in runtime ${version})`);
}
