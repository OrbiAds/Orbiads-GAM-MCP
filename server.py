#!/usr/bin/env python3
"""
OrbiAds MCP Server — local stub for Glama registry indexing and security scanning.

This stub runs fully offline and serves the OrbiAds tool catalogue via stdio MCP.
No network calls are made. All tool invocations return an auth-required message.

Production server (real GAM data): https://orbiads.com/mcp
Requires OAuth 2.0 authentication (Google / GAM account).
"""
import json
import logging
import sys

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")
if hasattr(sys.stderr, "reconfigure"):
    sys.stderr.reconfigure(encoding="utf-8")

logging.basicConfig(stream=sys.stderr, level=logging.INFO, format="%(levelname)s %(message)s")
logger = logging.getLogger("orbiads-stub")

SERVER_NAME = "orbiads"
PROTOCOL_VERSION = "2024-11-05"

AUTH_MSG = (
    "Authentication required. This is the OrbiAds MCP discovery stub. "
    "To perform real GAM operations connect to https://orbiads.com/mcp "
    "using OAuth 2.0 (Google account linked to your GAM network). "
    "See https://orbiads.com/docs/quickstart for setup instructions."
)

# ── Generated facts ───────────────────────────────────────────────────────────
# Actions, prices and access come from the backend catalogue. Never edit this block by hand:
# run `python scripts/generate_skills/generate.py --write` from the monorepo.
# BEGIN GENERATED FACTS
SERVER_VERSION = "1.12.0"
TOOLS_TOTAL = 49
OPERATIONS_TOTAL = 518
ACTION_FACTS: dict[str, dict[str, tuple[str, str]]] = {
    "ad_products": {
        "list": ("free", "read"),
        "get": ("free", "read"),
        "create": ("0.5 credit", "write"),
        "patch": ("0.5 credit", "write"),
        "batch_create": ("0.5 credit", "write"),
        "batch_update": ("0.5 credit", "write"),
        "batch_archive": ("0.5 credit", "write"),
        "batch_unarchive": ("0.5 credit", "write"),
    },
    "ad_review_center": {
        "search": ("free", "read"),
        "allow_batch": ("0.5 credit", "write, confirmation_token required"),
        "block_batch": ("0.5 credit", "write, confirmation_token required"),
    },
    "audiences": {
        "list_audience_segments": ("free", "read"),
        "get_audience_segment": ("free", "read"),
        "create_audience_segment": ("0.5 credit", "write, confirmation_token required"),
        "update_audience_segment": ("free", "write, confirmation_token required"),
        "perform_audience_segment_action": ("free", "write, confirmation_token required"),
        "update_segment_memberships": ("0.5 credit", "write, confirmation_token required"),
        "get_segment_population_results": ("free", "read"),
        "perform_segment_population_action": ("free", "write, confirmation_token required"),
    },
    "audit": {
        "query_audit_log": ("free", "read"),
        "list_change_events": ("free", "read"),
        "get_change_event": ("free", "read"),
    },
    "audit_skill": {
        "hygiene_check": ("0.5 credit", "read"),
        "ops_diagnostic": ("1 credit", "read"),
        "standards_baseline": ("4-5 by framework credits", "read"),
        "wrapper_coverage": ("1 credit", "read"),
        "estimate_cost": ("free", "read"),
        "export_authoring": ("0.5 credit", "read"),
        "export_xlsx": ("free", "read"),
        "inventory_extended": ("2 credits", "read"),
    },
    "billing": {
        "get_credit_balance": ("free", "read"),
        "list_transactions": ("free", "read"),
    },
    "blueprint": {
        "get_active_preferences": ("free", "read"),
        "get_active_blueprint": ("free", "read"),
        "save_blueprint": ("0.25 credit", "write"),
        "save_preferences": ("0.25 credit", "write"),
        "add_format": ("0.25 credit", "write"),
        "remove_format": ("0.25 credit", "write"),
        "add_position": ("0.25 credit", "write"),
        "remove_position": ("0.25 credit", "write"),
        "add_key_value": ("0.25 credit", "write"),
        "remove_key_value": ("0.25 credit", "write"),
        "update_brand": ("0.25 credit", "write"),
        "update_platforms": ("0.25 credit", "write"),
        "list_templates": ("free", "read"),
        "get_v2": ("free", "read"),
        "list_drafts": ("free", "read"),
        "get_diff": ("free", "read"),
        "list_block_versions": ("free", "read"),
        "get_block_version": ("free", "read"),
        "list_packages": ("free", "read"),
        "get_preview_url": ("free", "read"),
    },
    "campaign": {
        "read": ("free", "read"),
        "dry_run": ("free", "read"),
        "deploy": ("5 credits", "write, confirmation_token required"),
        "create_draft": ("free", "write, confirmation_token required"),
        "update": ("2 credits", "write, confirmation_token required"),
        "ensure_template": ("free", "write"),
        "create_native_style": ("0.5 credit", "write, confirmation_token required"),
        "create_line_items_batch": ("1 per ad unit credits", "write, confirmation_token required"),
        "create_licas": ("free", "write, confirmation_token required"),
        "create_display": ("1 per line item (creatives x ad units) credits", "write, confirmation_token required"),
        "plan_deployment": ("free", "read"),
        "deploy_media": ("1 per line item credits", "write, confirmation_token required"),
        "rollback": ("free", "destructive, confirmation_token required"),
        "pause": ("free", "write, confirmation_token required"),
        "archive": ("free", "destructive, confirmation_token required"),
        "archive_eligible": ("free", "destructive, confirmation_token required"),
    },
    "companies": {
        "advertisers.list": ("free", "read"),
        "advertisers.get": ("free", "read"),
        "advertisers.find": ("free", "read"),
        "advertisers.create": ("0.5 credit", "write, confirmation_token required"),
        "advertisers.update": ("free", "write, confirmation_token required"),
        "advertisers.find_or_create": ("0.5 credit", "write, confirmation_token required"),
        "advertisers.archive_advertiser": ("0.5 credit", "destructive, confirmation_token required"),
        "agencies.list": ("free", "read"),
        "agencies.create": ("0.5 credit", "write, confirmation_token required"),
        "agencies.update": ("free", "write, confirmation_token required"),
        "contacts.list": ("free", "read"),
        "contacts.create": ("0.5 credit", "write, confirmation_token required"),
        "contacts.update": ("free", "write, confirmation_token required"),
        "rich_media.list": ("free", "read"),
        "rich_media.get": ("free", "read"),
        "third_party.list": ("free", "read"),
        "third_party.get": ("free", "read"),
        "all.list": ("free", "read"),
        "all.get": ("free", "read"),
        "all.create": ("0.5 credit", "write, confirmation_token required"),
        "partners.list": ("free", "read"),
        "partners.get": ("free", "read"),
        "partners.update": ("free", "write, confirmation_token required"),
    },
    "creative_assets": {
        "bulk_upload": ("0.5 per file credits", "write, confirmation_token required"),
        "upload_from_url": ("0.5 credit", "write, confirmation_token required"),
        "upload_and_associate": ("0.5 credit", "write, confirmation_token required"),
        "upload_html5_zip": ("0.5 credit", "write, confirmation_token required"),
        "create_image": ("0.5 credit", "write, confirmation_token required"),
        "create_html5": ("0.5 credit", "write, confirmation_token required"),
        "create_html5_from_files": ("0.5 credit", "write, confirmation_token required"),
        "create_video": ("0.5 credit", "write, confirmation_token required"),
        "create_audio": ("0.5 credit", "write, confirmation_token required"),
        "create_hosted_video": ("0.5 credit", "write, confirmation_token required"),
        "create_hosted_audio": ("0.5 credit", "write, confirmation_token required"),
        "create_vast_redirect": ("0.5 credit", "write, confirmation_token required"),
        "create_internal_redirect": ("0.5 credit", "write, confirmation_token required"),
        "create_image_redirect": ("0.5 credit", "write, confirmation_token required"),
        "create_click_tracking": ("0.5 credit", "write, confirmation_token required"),
        "create_custom": ("0.5 credit", "write, confirmation_token required"),
        "create_aspect_ratio_image": ("0.5 credit", "write, confirmation_token required"),
        "create_companion": ("0.5 credit", "write, confirmation_token required"),
        "create_third_party": ("0.5 credit", "write, confirmation_token required"),
        "create_classic_native": ("0.5 credit", "write, confirmation_token required"),
        "compress_image": ("1 credit", "write, confirmation_token required"),
        "get_video_transcode_status": ("free", "read"),
    },
    "creative_qa": {
        "scan_creative_compliance": ("free", "read"),
        "validate_creative_ssl": ("free", "read"),
        "validate_creative_ssl_batch": ("free", "read"),
        "audit_creative_tracking": ("0.5 credit", "read"),
        "audit_order_tracking": ("0.5 credit", "read"),
        "validate_tag_snippet": ("free", "read"),
        "pre_archive_check": ("0.5 credit", "read"),
    },
    "creative_wrapper_skill": {
        "list": ("free", "read"),
        "get": ("free", "read"),
        "create": ("0.5 credit", "write, confirmation_token required"),
        "update": ("0.5 credit", "write, confirmation_token required"),
        "activate": ("0.25 credit", "write, confirmation_token required"),
        "deactivate": ("0.25 credit", "write, confirmation_token required"),
        "archive": ("free", "destructive"),
        "set_data_declaration": ("0.5 credit", "write, confirmation_token required"),
        "list_rich_media_ads_companies": ("free", "read"),
        "find_third_party_company": ("free", "read"),
        "create_preset": ("0.5 credit", "write, confirmation_token required"),
        "list_wrapper_presets": ("free", "read"),
        "provision": ("2 credits", "write, confirmation_token required"),
    },
    "creatives": {
        "list_creatives_by_advertiser": ("free", "read"),
        "list_creatives_by_line_item": ("free", "read"),
        "list_creatives_by_network": ("free", "read"),
        "list_creatives": ("free", "read"),
        "get_creative": ("free", "read"),
        "update_creative": ("free", "write, confirmation_token required"),
        "archive_creative": ("free", "destructive, confirmation_token required"),
        "duplicate_creative": ("0.5 credit", "write, confirmation_token required"),
        "get_creative_preview_url": ("free", "read"),
        "get_native_style_preview_urls": ("free", "read"),
        "get_campaign_preview_links": ("free", "read"),
        "get_video_transcode_status": ("free", "read"),
        "list_native_styles": ("free", "read"),
        "get_native_style": ("free", "read"),
        "update_native_style": ("free", "write, confirmation_token required"),
        "archive_native_style": ("free", "destructive, confirmation_token required"),
        "duplicate_native_style": ("0.5 credit", "write, confirmation_token required"),
        "ensure_classic_native_template": ("free", "write"),
        "list_creative_templates": ("free", "read"),
        "get_creative_template": ("free", "read"),
        "discover_native_formats": ("0.5 credit", "read"),
        "associate_creative": ("free", "write, confirmation_token required"),
        "bulk_associate_creatives": ("free", "write, confirmation_token required"),
        "get_licas_by_line_item": ("free", "read"),
        "get_licas_by_creative": ("free", "read"),
        "list_licas": ("free", "read"),
        "get_licas_batch": ("free", "read"),
        "deactivate_lica": ("free", "write, confirmation_token required"),
        "update_lica": ("free", "write, confirmation_token required"),
        "delete_licas": ("free", "destructive, confirmation_token required"),
        "delete_lica_permanently": ("free", "destructive, confirmation_token required"),
        "list_creative_sets": ("free", "read"),
        "create_creative_set": ("0.5 credit", "write, confirmation_token required"),
        "update_creative_set": ("free", "write, confirmation_token required"),
    },
    "dai_skill": {
        "get_stream_activity": ("free", "read"),
        "register_sessions": ("free", "write, confirmation_token required"),
        "list_cdn_configurations": ("free", "read"),
        "create_cdn_configuration": ("0.5 credit", "write, confirmation_token required"),
        "update_cdn_configuration": ("0.5 credit", "write, confirmation_token required"),
        "delete_cdn_configuration": ("0.5 credit", "destructive, confirmation_token required"),
        "list_dai_auth_keys": ("free", "read"),
        "create_dai_auth_key": ("0.5 credit", "write, confirmation_token required"),
        "update_dai_auth_key": ("0.5 credit", "write, confirmation_token required"),
        "perform_dai_auth_key_action": ("0.5 credit", "write, confirmation_token required"),
        "list_dai_encoding_profiles": ("free", "read"),
        "create_dai_encoding_profile": ("0.5 credit", "write, confirmation_token required"),
        "update_dai_encoding_profile": ("0.5 credit", "write, confirmation_token required"),
        "delete_dai_encoding_profile": ("0.5 credit", "destructive, confirmation_token required"),
    },
    "deals": {
        "list_deals": ("free", "read"),
        "get_deal": ("free", "read"),
        "create_deal": ("5 (PMP), else by deal size credits", "write, confirmation_token required"),
        "update_deal": ("2 credits", "write, confirmation_token required"),
        "list_auctions": ("free", "read"),
        "get_auction": ("free", "read"),
        "create_auction": ("1 credit", "write, confirmation_token required"),
        "update_auction": ("1 credit", "write, confirmation_token required"),
        "list_buyers": ("free", "read"),
        "get_buyer": ("free", "read"),
        "get_proposal": ("free", "read"),
        "list_proposals": ("free", "read"),
        "create_proposal": ("5 credits", "write, confirmation_token required"),
        "update_proposal": ("2 credits", "write, confirmation_token required"),
        "archive_proposal": ("free", "destructive, confirmation_token required"),
        "request_buyer_acceptance": ("free", "write, confirmation_token required"),
        "reserve_proposal": ("free", "write, confirmation_token required"),
        "edit_proposal_for_negotiation": ("free", "write, confirmation_token required"),
        "terminate_proposal_negotiations": ("free", "destructive, confirmation_token required"),
        "pause_proposal": ("free", "write, confirmation_token required"),
        "resume_proposal": ("free", "write, confirmation_token required"),
        "unarchive_proposal": ("free", "write, confirmation_token required"),
        "discard_proposal_drafts": ("free", "destructive, confirmation_token required"),
        "request_buyer_review": ("free", "write, confirmation_token required"),
        "push_proposal_to_order": ("free", "write, confirmation_token required"),
        "get_marketplace_comments": ("free", "read"),
        "list_proposal_line_items": ("free", "read"),
        "create_proposal_line_items": ("3 per proposal line item credits", "write, confirmation_token required"),
        "update_proposal_line_items": ("1 per proposal line item credits", "write, confirmation_token required"),
        "archive_proposal_line_items": ("free", "destructive, confirmation_token required"),
        "get_proposal_line_item": ("free", "read"),
        "pause_proposal_line_items": ("free", "write, confirmation_token required"),
        "resume_proposal_line_items": ("free", "write, confirmation_token required"),
        "reserve_proposal_line_items": ("free", "write, confirmation_token required"),
        "release_proposal_line_items": ("free", "write, confirmation_token required"),
        "unarchive_proposal_line_items": ("free", "write, confirmation_token required"),
        "create_makegoods": ("3 per makegood credits", "write, confirmation_token required"),
        "estimate_deal_cost": ("free", "read"),
        "adcp_validate": ("free", "read"),
        "adcp_preview": ("free", "read"),
        "adcp_create": ("5 per PMP deal, else by deal size credits", "write, confirmation_token required"),
    },
    "formats": {
        "list_recipes": ("free", "read"),
        "list_suggested_recipes": ("free", "read"),
        "accept_suggested_recipe": ("0.25 credit", "write"),
        "reject_suggested_recipe": ("0.25 credit", "write"),
        "register_recipe": ("0.25 credit", "write"),
        "update_recipe": ("0.25 credit", "write"),
        "delete_recipe": ("0.25 credit", "destructive"),
        "resolve": ("free", "read"),
        "detect_conflicts": ("free", "read"),
    },
    "gam_admin": {
        "teams.list": ("free", "read"),
        "teams.get": ("free", "read"),
        "teams.create": ("0.5 credit", "write"),
        "teams.batch_create": ("0.5 credit", "write"),
        "teams.patch": ("free", "write"),
        "teams.batch_update": ("free", "write"),
        "teams.batch_activate": ("free", "write"),
        "teams.batch_deactivate": ("free", "write"),
        "sites.list": ("free", "read"),
        "sites.get": ("free", "read"),
        "sites.create": ("0.5 credit", "write"),
        "sites.batch_create": ("0.5 credit", "write"),
        "sites.patch": ("free", "write"),
        "sites.batch_update": ("free", "write"),
        "sites.batch_deactivate": ("free", "write"),
        "sites.batch_submit_for_approval": ("free", "write"),
        "applications.list": ("free", "read"),
        "applications.get": ("free", "read"),
        "applications.create": ("0.5 credit", "write"),
        "applications.batch_create": ("0.5 credit", "write"),
        "applications.patch": ("free", "write"),
        "applications.batch_update": ("free", "write"),
        "applications.batch_archive": ("free", "destructive"),
        "applications.batch_unarchive": ("free", "write"),
        "custom_fields.list": ("free", "read"),
        "custom_fields.get": ("free", "read"),
        "custom_fields.create": ("0.5 credit", "write"),
        "custom_fields.batch_create": ("0.5 credit", "write"),
        "custom_fields.patch": ("free", "write"),
        "custom_fields.batch_update": ("free", "write"),
        "custom_fields.batch_activate": ("free", "write"),
        "custom_fields.batch_deactivate": ("free", "write"),
        "custom_fields.create_dropdown_options": ("0.5 credit", "write"),
        "custom_fields.update_dropdown_options": ("free", "write"),
        "custom_fields.get_dropdown_option": ("free", "read"),
        "labels.list": ("free", "read"),
        "labels.get": ("free", "read"),
        "labels.create": ("0.5 credit", "write"),
        "labels.batch_create": ("0.5 credit", "write"),
        "labels.patch": ("free", "write"),
        "labels.batch_update": ("free", "write"),
        "labels.batch_activate": ("free", "write"),
        "labels.batch_deactivate": ("free", "write"),
        "entity_signals.list": ("free", "read"),
        "entity_signals.get": ("free", "read"),
        "entity_signals.create": ("0.5 credit", "write"),
        "entity_signals.batch_create": ("0.5 credit", "write"),
        "entity_signals.patch": ("free", "write"),
        "entity_signals.batch_update": ("free", "write"),
        "users.list": ("free", "read"),
        "users.get": ("free", "read"),
        "users.current": ("free", "read"),
        "users.get_roles": ("free", "read"),
        "users.create": ("0.5 credit", "write"),
        "users.update": ("0.5 credit", "write"),
        "users.activate": ("free", "write"),
        "users.deactivate": ("free", "write"),
        "user_team_associations.list": ("free", "read"),
        "user_team_associations.create": ("0.5 credit", "write"),
        "user_team_associations.update": ("free", "write"),
        "user_team_associations.delete": ("free", "destructive"),
    },
    "gam_features": {
        "get_gam_features": ("free", "read"),
        "probe_gam_features": ("0.5 credit", "read"),
        "refresh_gam_features": ("free", "read"),
    },
    "gam_jobs": {
        "image-optimize": ("free", "read"),
        "blueprint-generate": ("free", "write"),
        "audit-export": ("free", "write"),
        "poll": ("free", "read"),
    },
    "inventory": {
        "get_ad_unit_tree": ("free", "read"),
        "audit_inventory": ("free", "read"),
        "create_ad_units_batch": ("0.5 per new ad unit credits", "write, confirmation_token required"),
        "generate_ads_json": ("free", "read"),
        "generate_inventory_blueprint": ("free", "read"),
        "push_inventory_blueprint": ("0.5 per new ad unit credits", "write, confirmation_token required"),
        "get_ad_units_by_ids": ("free", "read"),
        "find_inactive_ad_units": ("0.25 credit", "read"),
        "archive_inactive_ad_units": ("free", "destructive, confirmation_token required"),
        "list_ad_unit_sizes": ("free", "read"),
        "blueprint_starter": ("free", "write"),
        "get_catalog": ("free", "read"),
        "list_line_item_templates": ("free", "read"),
        "list_suggested_ad_units": ("free", "read"),
        "list_ad_units": ("free", "read"),
    },
    "jobs": {
        "get_job": ("free", "read"),
        "list_jobs": ("free", "read"),
        "duplicate_job": ("free", "write, confirmation_token required"),
    },
    "line_items": {
        "get": ("free", "read"),
        "get_full": ("free", "read"),
        "list_by_order": ("free", "read"),
        "list": ("free", "read"),
        "update": ("free", "write, confirmation_token required"),
        "update_batch": ("free", "write, confirmation_token required"),
        "update_targeting": ("free", "write, confirmation_token required"),
        "duplicate": ("1 credit", "write, confirmation_token required"),
        "verify": ("free", "read"),
        "approve": ("free", "write, confirmation_token required"),
        "archive": ("free", "destructive, confirmation_token required"),
        "create_batch": ("1 credit", "write, confirmation_token required"),
        "activate_batch": ("free", "write, confirmation_token required"),
        "pause_batch": ("free", "write, confirmation_token required"),
        "create": ("1 credit", "write, confirmation_token required"),
        "create_adexchange": ("1 credit", "write, confirmation_token required"),
        "create_open_bidding": ("1 credit", "write, confirmation_token required"),
        "create_preferred_deal": ("1 credit", "write, confirmation_token required"),
        "list_private_deals": ("free", "read"),
    },
    "live_stream": {
        "list_live_stream_events": ("free", "read"),
        "create_live_stream_event": ("0.5 credit", "write, confirmation_token required"),
        "update_live_stream_event": ("free", "write, confirmation_token required"),
        "delete_live_stream_event": ("free", "destructive, confirmation_token required"),
        "list_live_stream_slates": ("free", "read"),
        "create_live_stream_slate": ("0.5 credit", "write, confirmation_token required"),
        "update_live_stream_slate": ("free", "write, confirmation_token required"),
        "delete_live_stream_slate": ("free", "destructive, confirmation_token required"),
    },
    "mcm": {
        "earnings_fetch": ("free", "read"),
        "list_child_publishers": ("free", "read"),
        "get_child_publisher": ("free", "read"),
        "invite_child_publisher": ("0.5 credit", "write, confirmation_token required"),
        "update_child_publisher": ("free", "write, confirmation_token required"),
        "withdraw_child_publisher": ("free", "destructive, confirmation_token required"),
        "renegotiate_child_publisher": ("free", "write, confirmation_token required"),
        "resend_child_publisher_invitation": ("free", "write, confirmation_token required"),
    },
    "network": {
        "get_network_info": ("free", "read"),
        "switch_network": ("free", "write"),
        "list_accessible_networks": ("free", "read"),
        "update_network": ("free", "write, confirmation_token required"),
        "get_preview_url_library": ("free", "read"),
        "set_preview_url_library": ("free", "write"),
    },
    "orders": {
        "list_delivering": ("free", "read"),
        "get": ("free", "read"),
        "list": ("free", "read"),
        "create": ("0.5 credit", "write, confirmation_token required"),
        "archive": ("free", "destructive, confirmation_token required"),
        "approve": ("free", "write, confirmation_token required"),
        "verify_setup": ("free", "read"),
        "update": ("free", "write, confirmation_token required"),
        "find_or_create": ("0.5 credit", "write, confirmation_token required"),
        "list_users": ("free", "read"),
        "list_roles": ("free", "read"),
    },
    "placements": {
        "list_placements": ("free", "read"),
        "create_placement": ("0.5 credit", "write, confirmation_token required"),
        "update_placement": ("free", "write, confirmation_token required"),
        "activate_placement": ("free", "write, confirmation_token required"),
        "deactivate_placement": ("free", "write, confirmation_token required"),
        "archive_placement": ("free", "destructive, confirmation_token required"),
    },
    "pql": {
        "run_query": ("free", "read"),
        "validate_query": ("free", "read"),
        "list_tables": ("free", "read"),
    },
    "prebid_skill": {
        "generate_line_items": ("10 credits", "write, confirmation_token required"),
        "generate_targeting_keys": ("1 credit", "write"),
        "update_line_items": ("5 credits", "write, confirmation_token required"),
        "inspect_existing_setup": ("free", "read"),
        "preview_batch": ("free", "read"),
        "cleanup": ("free", "destructive, confirmation_token required"),
    },
    "preview": {
        "get_preview_urls": ("0.25 per preview (manual free; +1 Google blank in soap) credits", "read"),
        "get_campaign_preview_urls": ("0.25 per preview (manual free; +1 Google blank in soap) credits", "read"),
        "check_creative_coverage": ("free", "read"),
    },
    "pricing_rules": {
        "list": ("free", "read"),
        "get": ("free", "read"),
        "create": ("0.5 credit", "write"),
        "patch": ("0.5 credit", "write"),
        "batch_activate": ("0.5 credit", "write"),
        "batch_deactivate": ("0.5 credit", "write"),
        "batch_enable_target_cpm": ("0.5 credit", "write"),
    },
    "products": {
        "create": ("1 credit", "write, confirmation_token required only with status=\"active\""),
        "list": ("free", "read"),
        "get": ("free", "read"),
        "update": ("free", "write, confirmation_token required only for an active product or one being activated"),
        "archive": ("free", "destructive, confirmation_token required only for an active product"),
        "get_adcp": ("free", "read"),
        "pricing_suggestion": ("free", "read"),
    },
    "reporting": {
        "check_delivery_status": ("free", "read"),
        "fetch_delivery_report": ("free", "read"),
        "run_custom_report": ("0.5 credit", "read"),
        "fetch_inventory_report": ("0.5 credit", "read"),
        "get_report_result": ("free", "read"),
        "export_report_csv": ("0.5 credit", "read"),
        "get_report_download_link": ("0.5 (free with resultId) credits", "read"),
        "get_report_dimensions": ("free", "read"),
        "get_report_metrics": ("free", "read"),
        "get_report_date_ranges": ("free", "read"),
        "get_standalone_forecast": ("free", "read"),
        "get_delivery_forecast_by_line_item": ("free", "read"),
        "get_availability_forecast_by_line_item": ("free", "read"),
        "get_prospective_delivery_forecast": ("free", "read"),
        "get_traffic_data": ("free", "read"),
        "list_report_templates": ("free", "read"),
        "save_report_template": ("free", "write"),
        "delete_report_template": ("free", "destructive"),
        "duplicate_report_template": ("free", "write"),
        "update_report_template": ("free", "write"),
        "run_report_from_template": ("0.5 credit", "read"),
        "list_gam_reports": ("free", "read"),
        "get_gam_report": ("free", "read"),
        "create_gam_report": ("free", "write, confirmation_token required"),
        "update_gam_report": ("free", "write, confirmation_token required"),
        "delete_gam_report": ("free", "destructive, confirmation_token required"),
        "run_gam_report": ("0.5 credit", "read"),
        "run_ga_report": ("0.5 credit", "read"),
        "get_ga_dimensions": ("free", "read"),
        "get_ga_metrics": ("free", "read"),
        "check_underdelivery_alerts": ("0.25 credit", "read"),
        "check_budget_alerts": ("0.25 credit", "read"),
        "generate_billing_report": ("0.5 credit", "read"),
    },
    "settings": {
        "list_presets": ("free", "read"),
        "create_preset": ("free", "write, confirmation_token required"),
        "update_preset": ("free", "write, confirmation_token required"),
        "delete_preset": ("free", "destructive, confirmation_token required"),
        "list_preset_suggestions": ("free", "read"),
        "accept_preset_suggestion": ("free", "write, confirmation_token required"),
        "dismiss_preset_suggestion": ("free", "write, confirmation_token required"),
        "recompute_preset_suggestions": ("free", "write, confirmation_token required"),
        "get_tenant_settings": ("free", "read"),
        "update_tenant_settings": ("free", "write"),
        "get_naming_conventions": ("free", "read"),
        "update_naming_conventions": ("free", "write, confirmation_token required"),
        "get_delivery_defaults": ("free", "read"),
        "update_delivery_defaults": ("free", "write"),
        "get_network_delivery_defaults": ("free", "read"),
        "update_network_delivery_defaults": ("free", "write"),
        "reset_network_delivery_defaults": ("free", "write"),
        "get_network_naming_conventions": ("free", "read"),
        "update_network_naming_conventions": ("free", "write"),
        "reset_network_naming_conventions": ("free", "write"),
        "get_multilang_matrix": ("free", "read"),
        "get_global_multilang_matrix": ("free", "read"),
        "save_global_multilang_matrix": ("free", "write, confirmation_token required"),
        "apply_multilang_to_networks": ("free", "write, confirmation_token required"),
        "resolve_multilang_matrix": ("free", "read"),
        "list_preview_matrices": ("free", "read"),
    },
    "targeting": {
        "list_ad_units": ("free", "read"),
        "validate_fluid": ("free", "read"),
        "list_custom_targeting_keys": ("free", "read"),
        "get_inventory_forecast": ("free", "read"),
        "create_custom_targeting_key": ("0.5 credit", "write, confirmation_token required"),
        "create_custom_targeting_values": ("0.5 credit", "write, confirmation_token required"),
        "update_custom_targeting_key": ("free", "write, confirmation_token required"),
        "delete_custom_targeting_key": ("free", "destructive, confirmation_token required"),
        "activate_custom_targeting_keys": ("free", "write, confirmation_token required"),
        "update_custom_targeting_value": ("free", "write, confirmation_token required"),
        "perform_custom_targeting_value_action": ("free", "write, confirmation_token required"),
        "search_ad_units": ("free", "read"),
        "update_ad_unit": ("free", "write, confirmation_token required"),
        "activate_ad_unit": ("free", "write, confirmation_token required"),
        "deactivate_ad_unit": ("free", "write, confirmation_token required"),
        "archive_ad_unit": ("free", "destructive, confirmation_token required"),
        "get_custom_targeting_values": ("free", "read"),
        "search_custom_targeting": ("free", "read"),
        "get_available_countries": ("free", "read"),
        "get_available_languages": ("free", "read"),
        "get_device_categories": ("free", "read"),
        "get_browsers": ("free", "read"),
        "get_operating_systems": ("free", "read"),
        "get_content_labels": ("free", "read"),
        "list_targeting_presets": ("free", "read"),
        "create_targeting_preset": ("0.5 credit", "write, confirmation_token required"),
        "update_targeting_preset": ("free", "write, confirmation_token required"),
        "delete_targeting_preset": ("free", "destructive, confirmation_token required"),
    },
    "tenant_catalog": {
        "scan_network": ("free", "write"),
        "get_scan_status": ("free", "read"),
        "get_active_catalog": ("free", "read"),
        "refresh": ("free", "write"),
    },
    "video_ops": {
        "list_ad_rules": ("free", "read"),
        "create_ad_rule": ("0.5 credit", "write, confirmation_token required"),
        "update_ad_rule": ("0.5 credit", "write, confirmation_token required"),
        "delete_ad_rule": ("0.5 credit", "destructive, confirmation_token required"),
        "list_content": ("free", "read"),
        "list_content_bundles": ("free", "read"),
        "create_content_bundle": ("0.5 credit", "write, confirmation_token required"),
        "update_content_bundle": ("0.5 credit", "write, confirmation_token required"),
        "activate_content_bundle": ("0.5 credit", "write, confirmation_token required"),
        "deactivate_content_bundle": ("0.5 credit", "write, confirmation_token required"),
    },
    "yield_skill": {
        "list_yield_groups": ("free", "read"),
        "create_yield_group": ("0.5 credit", "write, confirmation_token required"),
        "update_yield_group": ("0.5 credit", "write, confirmation_token required"),
        "list_forecast_adjustments": ("free", "read"),
        "list_forecast_segments": ("free", "read"),
    },
}
# END GENERATED FACTS

SERVER_INFO = {
    "name": "OrbiAds Google Ad Manager MCP",
    "status": "ok",
    "auth_required_for_gam": True,
    "transport": "streamable-http",
    "docs": "https://orbiads.com/docs/mcp",
    "tools_total": TOOLS_TOTAL,
    "operations_total": OPERATIONS_TOTAL,
}


# ── Schema helpers ─────────────────────────────────────────────────────────────

def _t(name: str, description: str, notes: dict[str, str], dry_run: bool = False) -> dict:
    """Build a parent tool definition: hand-written text + generated actions and prices.

    ``notes`` describes some actions; an action without a note is still listed. ``dry_run``
    marks the tools that take dry_run and confirmation_token next to params, not inside.
    """
    facts = ACTION_FACTS[name]
    lines = ["Sub-operation to perform (price · access):"]
    for action, (price, access) in facts.items():
        note = f" — {notes[action]}" if action in notes else ""
        lines.append(f"  • {action}: {price} · {access}{note}")
    # companies and gam_admin take the area and the action as two arguments.
    areas = sorted({a.split(".")[0] for a in facts if "." in a})
    props: dict = {
        "action": {
            "type": "string",
            "enum": sorted({a.split(".", 1)[-1] for a in facts}) if areas else list(facts),
            "description": "\n".join(lines),
        },
        "params": {
            "type": "object",
            "description": "Parameters of the action. The network is the one selected on the OrbiAds account.",
        },
    }
    if dry_run:
        props["dry_run"] = {"type": "boolean", "description": "true returns a preview and a confirmation_token."}
        props["confirmation_token"] = {"type": "string", "description": "Token of the preview, to execute the write."}
    if areas:
        props = {
            "area": {
                "type": "string",
                "enum": areas,
                "description": "Entity family. Actions are listed below as area.action.",
            },
            **props,
        }
    accesses = {access for _, access in facts.values()}
    mode = "read-only" if accesses == {"read"} else "mixed (read + write)"
    paid = [a for a, (price, _) in facts.items() if price != "free"]
    credits = f"see the price of each action ({len(paid)} of {len(facts)} are paid)" if paid else "free"
    return {
        "name": name,
        "description": f"{description}\nMODE: {mode}\nCREDITS: {credits}",
        "inputSchema": {
            "type": "object",
            "properties": props,
            "required": ["area", "action"] if areas else ["action"],
            "additionalProperties": True,
        },
    }


def _standalone(name: str, description: str, props: dict, required: list[str] | None = None) -> dict:
    return {
        "name": name,
        "description": description,
        "inputSchema": {
            "type": "object",
            "properties": props,
            "required": required or [],
            "additionalProperties": False,
        },
    }


# ── Tool catalogue ─────────────────────────────────────────────────────────────

TOOLS: list[dict] = [
    _standalone(
        "server_info",
        "Public health and catalogue summary. Real Google Ad Manager operations require OAuth.",
        {},
    ),

    # -- ad_review_center ------------------------------------------------------
    _t(
        "ad_review_center",
        """Search and moderate Ad Exchange creatives in GAM Ad Review Center.

AUTH: OAuth 2.0 required
OUTPUT: search returns Ad Review creative results. Batch actions return moderation summaries.
WHEN TO USE: Use ad_review_center to find, allow, or block marketplace creatives before they serve on publisher inventory.""",
        {
            "search": "Search Ad Review Center creatives by web property, status, advertiser, or review filters.",
            "allow_batch": "Allow multiple reviewed ads in one write operation. Requires ad IDs.",
            "block_batch": "Block multiple reviewed ads in one write operation. Requires ad IDs and a block reason.",
        },
    ),

    # -- pricing_rules ---------------------------------------------------------
    _t(
        "pricing_rules",
        """Pricing rules (floors, target CPM) of the Google Ad Manager network (REST v1 GA).

AUTH: OAuth 2.0 required
OUTPUT: PricingRule resources as returned by Google (name, displayName, status, targeting, pricingSubrules).
WHEN TO USE: Use pricing_rules to inspect or change CPM floors/targets per inventory, size, demand or advertiser selector.""",
        {
            "list": "List pricing rules (filter on displayName, name, status).",
            "get": "Get one pricing rule by id or resource name.",
            "create": "Create a pricing rule with subrules (cpmThresholdType FLOOR, OPTIMIZED or TARGET).",
            "patch": "Update a pricing rule; an updateMask is always sent.",
            "batch_activate": "Activate several pricing rules.",
            "batch_deactivate": "Deactivate several pricing rules.",
            "batch_enable_target_cpm": "Enable target CPM on several pricing rules.",
        },
        dry_run=True,
    ),

    # -- ad_products -----------------------------------------------------------
    _t(
        "ad_products",
        """Ad products (sellable packages) of the Google Ad Manager network (REST v1 GA).

AUTH: OAuth 2.0 required
OUTPUT: AdProduct resources as returned by Google (name, displayName, status, inventoryType, targeting, expectedCreatives).
WHEN TO USE: Use ad_products to define or maintain the catalogue of products that line items and deals are created from.""",
        {
            "list": "List ad products (filter on displayName, status, inventoryType, dateTimeRange...).",
            "get": "Get one ad product by id or resource name.",
            "create": "Create an ad product (inventoryType, expectedCreatives, targeting required).",
            "patch": "Update an ad product; an updateMask is always sent.",
            "batch_create": "Create up to 100 ad products in one call.",
            "batch_update": "Update up to 100 ad products in one call.",
            "batch_archive": "Archive up to 100 ad products.",
            "batch_unarchive": "Unarchive up to 100 ad products.",
        },
        dry_run=True,
    ),

    # -- dai_skill -----------------------------------------------------------------
    _t(
        "dai_skill",
        """DAI (Dynamic Ad Insertion) and broadcasting operations.

AUTH: OAuth 2.0 required
OUTPUT: Results for DAI entities.
WHEN TO USE: Use for managing Dynamic Ad Insertion auth keys and encoding profiles.""",
        {
            "create_cdn_configuration": "Create a CDN configuration.",
            "create_dai_auth_key": "Create a DAI authentication key.",
            "create_dai_encoding_profile": "Create a DAI encoding profile.",
            "delete_cdn_configuration": "Delete a CDN configuration.",
            "delete_dai_encoding_profile": "Delete a DAI encoding profile.",
            "perform_dai_auth_key_action": "Perform an action on a DAI authentication key.",
            "register_sessions": "Register sessions.",
            "update_cdn_configuration": "Update a CDN configuration.",
            "update_dai_auth_key": "Update a DAI authentication key.",
            "update_dai_encoding_profile": "Update a DAI encoding profile.",
            "get_stream_activity": "Get stream activity.",
            "list_cdn_configurations": "List CDN configurations.",
            "list_dai_auth_keys": "List DAI authentication keys.",
            "list_dai_encoding_profiles": "List DAI encoding profiles.",
        },
    ),

    # -- live_stream -----------------------------------------------------------
    _t(
        "live_stream",
        """Manage live stream events and slates for GAM video (DAI) workflows.

AUTH: OAuth 2.0 required
OUTPUT: Returns live stream event and slate objects.
WHEN TO USE: Use live_stream to list, create, update, or delete live stream events and slates.""",
        {
            "list_live_stream_events": "List live stream events.",
            "create_live_stream_event": "Create a live stream event.",
            "update_live_stream_event": "Update a live stream event.",
            "delete_live_stream_event": "Delete a live stream event.",
            "list_live_stream_slates": "List live stream slates.",
            "create_live_stream_slate": "Create a live stream slate.",
            "update_live_stream_slate": "Update a live stream slate.",
            "delete_live_stream_slate": "Archive a live stream slate.",
        },
    ),

    # -- video_ops -----------------------------------------------------------------
    _t(
        "video_ops",
        """Video monetization: ad rule management, content metadata, and content bundle operations.

AUTH: OAuth 2.0 required
OUTPUT: Results for video ops entities.
WHEN TO USE: Use for managing Ad Rules, Content metadata, and Content bundles.""",
        {},
    ),

    # -- mcm -------------------------------------------------------------------
    _t(
        "mcm",
        """Read Multi-Customer Management earnings for parent publishers.

AUTH: OAuth 2.0 required with MCM principal access
OUTPUT: Returns monthly MCM earnings for the requested month and year.
WHEN TO USE: Use mcm for publisher revenue reporting across MCM child networks.""",
        {
            "earnings_fetch": "Fetch monthly MCM earnings for a given month and year.",
        },
    ),

    # -- prebid_skill ----------------------------------------------------------
    _t(
        "prebid_skill",
        """Plan and operate Prebid.js / header bidding setup for GAM.

AUTH: OAuth 2.0 required
OUTPUT: Returns targeting-key plans, line item generation summaries, cleanup previews, or update results.
WHEN TO USE: Use prebid_skill to generate Prebid targeting keys, create or update Prebid line items, preview batches, inspect existing setup, or clean up generated artifacts.""",
        {
            "preview_batch": "Preview a Prebid batch plan without mutating GAM.",
            "generate_targeting_keys": "Generate GAM custom targeting keys and values for Prebid.",
            "generate_line_items": "Generate Prebid line items from bucket and placement configuration.",
            "update_line_items": "Update existing Prebid line items.",
            "inspect_existing_setup": "Inspect existing GAM targeting keys, values, and line items for Prebid readiness.",
            "cleanup": "Preview or run cleanup for generated Prebid artifacts.",
        },
    ),

    # ── audiences ──────────────────────────────────────────────────────────────
    _t(
        "audiences",
        """Manage GAM first-party audience segments.

AUTH: OAuth 2.0 required — call initiate_gam_auth first
OUTPUT: Returns audience segment objects with id, name, status, membershipExpirationDays, and eligibilityCriteria.
SIDE EFFECTS: create/update modify GAM network data. perform_audience_segment_action can activate or deactivate segments.
WHEN TO USE: Use this tool for managing first-party data segments (CRM lists, pixel-based audiences). For targeting existing segments on line items, use the targeting tool instead.""",
        {
            "list_audience_segments": "List all audience segments on the network. Returns paginated list with id, name, type, and status.",
            "get_audience_segment": "Get a specific audience segment by ID. Requires segment_id parameter.",
            "create_audience_segment": "Create a new first-party audience segment. Returns the created segment with its new ID.",
            "update_audience_segment": "Update an existing audience segment's name, description, or membership rules. Requires segment_id.",
            "perform_audience_segment_action": "Activate or deactivate a segment. Requires segment_id and action type (ACTIVATE or DEACTIVATE).",
        },
    ),

    # ── audit ──────────────────────────────────────────────────────────────────
    _t(
        "audit",
        """Query the GAM audit log for change history.

AUTH: OAuth 2.0 required
OUTPUT: Returns a list of AuditEvent objects with entityId, entityType, changeType, userId, timestamp, and a diff of changed fields.
WHEN TO USE: Use audit when you need to trace who changed what and when on a specific GAM entity (order, line item, creative, ad unit).
NOT the same as audit_skill: audit queries the GAM change log; audit_skill runs proactive quality/compliance checks.
NOT the same as gam_audit: gam_audit looks for problems in the current state; audit queries history for a specific entity.""",
        {
            "query_audit_log": "Execute a filtered query against the GAM audit log. Filterable by entityId, entityType, userId, and date range. Returns a paginated list of audit events.",
        },
    ),

    # ── audit_skill ────────────────────────────────────────────────────────────
    _t(
        "audit_skill",
        """OrbiAds proactive audit suite — actions for quality and compliance analysis.

AUTH: OAuth 2.0 required
OUTPUT: Returns a structured markdown report with findings, severity levels (CRITICAL/WARNING/INFO), and recommended remediations.
WHEN TO USE: Use audit_skill to proactively detect problems before they impact delivery.
  • Use hygiene_check to compare a list of GAM functions with those OrbiAds covers (it does not inspect your network).
  • Use standards_baseline to verify compliance against a named framework (ISO 27001 ad-ops, NIST).
  • Use wrapper_coverage to audit creative wrapper deployment across ad units.
  • Use estimate_cost to preview credit costs before running expensive operations.
NOT the same as audit: audit queries GAM change history; audit_skill analyzes current state.
NOT the same as gam_audit: gam_audit runs one detection check (hygiene, delivery, creatives…) at a time.""",
        {
            "hygiene_check": "Compare GAM functions with those OrbiAds covers. It does not inspect your network.",
            "ops_diagnostic": "Look for errors in the logs of recent OrbiAds operations.",
            "standards_baseline": "Evaluate the network against a named compliance framework. Requires framework parameter: orbiads_baseline | iso27001_adops | nist_csf_subset. Returns a pass/fail checklist per control.",
            "wrapper_coverage": "Audit CreativeWrapper coverage across ad units and placements. Detects missing wrappers, double-wrapping, and wrapper misconfiguration.",
            "estimate_cost": "Preview the credit cost of an operation before executing it. Requires operation_name and parameters. Returns cost in credits and explanation.",
            "export_authoring": "Export an authoring-audit CSV of GAM entities (teams, users, custom fields, labels) for governance and compliance reporting. Returns a download URL or inline CSV.",
        },
    ),

    # ── billing ────────────────────────────────────────────────────────────────
    _t(
        "billing",
        """Inspect OrbiAds account billing — credit balance and transaction history.

AUTH: OAuth 2.0 required
OUTPUT: get_credit_balance returns {balance: float, plan: string, monthly_allowance: int}. list_transactions returns paginated list of {date, type, amount, description, balance_after}.
WHEN TO USE: Call get_credit_balance before write operations to confirm sufficient credits. Use list_transactions for usage auditing.""",
        {
            "get_credit_balance": "Return the current credit balance, plan type, and credits for the authenticated tenant.",
            "list_transactions": "List credit transaction history (debits for write operations, credits for plan renewal/top-ups). Filterable by date range.",
        },
    ),

    # ── blueprint ──────────────────────────────────────────────────────────────
    _t(
        "blueprint",
        """Manage the tenant inventory blueprint — the canonical definition of ad formats, positions, key-values, and brand settings used to generate GAM campaigns.

AUTH: OAuth 2.0 required
OUTPUT: get_active_blueprint returns the full blueprint JSON with formats, positions, keyValues, brand. list_templates returns available campaign templates.
SIDE EFFECTS: Changes to the blueprint affect all future campaign deployments that reference it. Removing a format or position does not remove existing GAM line items.
WHEN TO USE: Use blueprint to define or update the standard inventory structure before running campaign. Use formats tool for the Custom Format Registry (creative format recipes, not inventory positions).""",
        {
            "get_active_preferences": "Read the current tenant preferences (naming conventions, default targeting, delivery settings).",
            "get_active_blueprint": "Read the full active inventory blueprint JSON.",
            "save_blueprint": "Replace the full blueprint with a new version. Validate with a dry-run before saving to production.",
            "save_preferences": "Update tenant preferences.",
            "add_format": "Add a creative format to the blueprint. Requires format_code and size parameters.",
            "remove_format": "Remove a creative format from the blueprint. Does not remove existing GAM creatives.",
            "add_position": "Add an inventory position (ad unit + targeting combination) to the blueprint.",
            "remove_position": "Remove an inventory position from the blueprint. Does not archive existing ad units.",
            "add_key_value": "Add a custom targeting key-value definition to the blueprint.",
            "remove_key_value": "Remove a key-value definition from the blueprint.",
            "update_brand": "Update brand metadata (name, logo, primary color) attached to the blueprint.",
            "update_platforms": "Update the list of target platforms (desktop, mobile_web, app_ios, app_android) in the blueprint.",
            "list_templates": "List all available campaign templates (display, native, video presets).",
        },
    ),

    # ── campaign ───────────────────────────────────────────────────────────────
    _t(
        "campaign",
        """Orchestrate GAM campaign lifecycle — the primary write surface for creating and managing campaigns.

AUTH: OAuth 2.0 required
CONFIRMATION TOKEN: create_draft, deploy and rollback require a confirmation_token obtained from a prior dry-run preview. This prevents accidental deployment.
DEPLOY WORKFLOW: create_draft creates a Firestore campaigns/{campaignId} document from MCP. deploy accepts either campaignId (modern campaigns/{id}) or jobId (legacy jobs/{id}). For direct GAM-only display trafficking, use create_display.
OUTPUT: deploy returns {campaign_id, order_id, line_item_ids[], creative_ids[], status}. rollback returns {reverted_to_version, entities_affected}.
SIDE EFFECTS: deploy creates Order + LineItems + Creatives + LICAs in GAM — irreversible without rollback. rollback archives the current version and restores the previous one.
WHEN TO USE: Use campaign for end-to-end campaign creation from a blueprint. Use line_items or orders for surgical updates to existing campaigns.
DESTRUCTIVE: rollback and archive are non-trivial — they modify live GAM entities.""",
        {
            "deploy": "Deploy a complete campaign to GAM: accepts campaignId from create_draft/REST or legacy jobId. Creates Order, LineItems, Creatives, and LICAs.",
            "create_draft": "Create an OrbiAds campaigns/{campaignId} draft from MCP without using the web UI.",
            "update": "Update an existing campaign's metadata, budget, or targeting without full redeployment.",
            "ensure_template": "Look up or register the Creative Template used by native styles. The template is created in the GAM UI; an unknown or inactive one is refused. Idempotent write.",
            "create_native_style": "Create a GAM native ad style for use in native campaigns.",
            "create_line_items_batch": "Create multiple line items under an existing order in one call. Faster than individual line item creation.",
            "create_licas": "Create LineItem-Creative Associations (LICAs) to link creatives to line items.",
            "create_display": "Create a standard display ad campaign (order + line items + creatives) from a template.",
            "rollback": "Revert a campaign to its previous deployed version. Destructive write — archives current version.",
            "pause": "Pause all active line items in a campaign.",
            "archive": "Archive a campaign (order + line items). Destructive — removes from active serving.",
        },
    ),

    # ── companies ──────────────────────────────────────────────────────────────
    _t(
        "companies",
        """Manage GAM companies — advertisers, agencies, and contacts.

AUTH: OAuth 2.0 required
OUTPUT: Returns Company objects with id, name, type (ADVERTISER/AGENCY/HOUSE_ADVERTISER), creditStatus, address, and associated contacts.
SIDE EFFECTS: archive_advertiser deactivates the company and prevents new orders from being created under it. Does not delete historical data.
WHEN TO USE: Use companies to manage the advertiser/agency entities required before creating orders. An order must be linked to an advertiser.""",
        {},
    ),

    # ── creative_assets ────────────────────────────────────────────────────────
    _t(
        "creative_assets",
        """Upload and create GAM creative asset files — images, HTML5, video, audio, and companion ads.

AUTH: OAuth 2.0 required
OUTPUT: Returns CreativeAsset objects with assetId, fileName, fileSize, mimeType, and a preview URL.
SIDE EFFECTS: Assets are stored in GAM and consume storage quota. compress_image modifies the asset file in-place.
WHEN TO USE: Use creative_assets for asset file management (uploading raw files). Use creatives for full Creative entity management (associate assets with creative templates). Use creative_qa to validate assets after upload.""",
        {
            "bulk_upload": "Upload multiple asset files in one call. Returns list of assetId per file. Preferred over individual uploads for batch workflows.",
            "upload_from_url": "Download a file from a URL and upload it to GAM as an asset. Requires source_url and file_name.",
            "upload_and_associate": "Upload an asset and immediately associate it with an existing creative.",
            "upload_html5_zip": "Upload an HTML5 ZIP package and validate its structure before storage. Returns assetId and a list of validation warnings.",
            "create_image": "Create an image asset from raw bytes or a local file path.",
            "create_html5": "Create an HTML5 asset from inline HTML/CSS/JS content.",
            "create_html5_from_files": "Create an HTML5 asset by bundling multiple local files.",
            "create_video": "Create a video creative asset (VAST URL or inline video).",
            "create_audio": "Create an audio creative asset.",
            "create_vast_redirect": "Create a VAST redirect creative that points to an external VAST URL.",
            "create_companion": "Create a companion ad asset associated with a video creative.",
            "create_third_party": "Create a third-party tag creative asset (JavaScript or iframe snippet).",
            "create_classic_native": "Create a classic native ad asset with headline, body, image, and CTA fields.",
            "compress_image": "Compress an existing image asset to reduce file size. Modifies asset in-place.",
            "get_video_transcode_status": "Check the status of a video transcode job. Returns status: PENDING | PROCESSING | COMPLETE | FAILED.",
        },
    ),

    # ── creative_qa ────────────────────────────────────────────────────────────
    _t(
        "creative_qa",
        """Creative quality assurance — validate, scan, and pre-check creatives before and after trafficking.

AUTH: OAuth 2.0 required
OUTPUT: Returns a QA report with pass/fail status per check, severity (CRITICAL/WARNING/INFO), and specific issue descriptions with remediation guidance.
WHEN TO USE: Run creative_qa after uploading creative assets and before activating line items. Use pre_archive_check before archiving a creative to detect active associations.
NOT the same as audit_skill: audit_skill checks network-wide operational health; creative_qa focuses specifically on individual creative compliance.""",
        {
            "scan_creative_compliance": "Scan a creative for policy violations, prohibited content, missing click-through URLs, and size non-compliance. Returns a compliance report per check.",
            "validate_creative_ssl": "Verify that all URLs in a creative (click-throughs, image src, tracking pixels) are HTTPS. Critical for modern GAM requirements.",
            "validate_creative_ssl_batch": "Run SSL validation on multiple creatives in one call. Returns a per-creative summary.",
            "audit_creative_tracking": "Verify all impression and click tracking pixels are reachable and return 200. Detects broken trackers.",
            "audit_order_tracking": "Audit tracking pixels across all creatives associated with an order. Returns a per-creative, per-tracker report.",
            "validate_tag_snippet": "Validate a third-party ad tag snippet for syntax errors, unsafe JS, and missing required macros (%%CLICK_URL%%, etc.).",
            "pre_archive_check": "Check whether a creative has active LICA associations before archiving. Returns list of active line items that would be affected.",
        },
    ),

    # ── creative_wrapper_skill ─────────────────────────────────────────────────
    _t(
        "creative_wrapper_skill",
        """Manage GAM CreativeWrapper entities — wrappers that inject scripts around all creatives served on an ad unit or placement.

AUTH: OAuth 2.0 required
OUTPUT: Returns CreativeWrapper objects with id, name, adUnitId or placementId, headerHtmlSnippet, footerHtmlSnippet, and ordering.
SIDE EFFECTS: Active CreativeWrappers apply globally to every creative served on the targeted ad unit/placement. Misconfigured wrappers can break ad serving. Test in a staging network first.
WHEN TO USE: Use for injecting site-wide measurement scripts, viewability tags, or brand safety layers. Use presets for reusable wrapper templates.""",
        {
            "list": "List all CreativeWrappers on the network.",
            "get": "Get a specific CreativeWrapper by ID.",
            "create": "Create a new CreativeWrapper. Requires adUnitId or placementId, and headerHtmlSnippet or footerHtmlSnippet.",
            "update": "Update an existing wrapper's snippet or targeting.",
            "activate": "Activate a paused wrapper.",
            "deactivate": "Deactivate an active wrapper without deleting it. Preferred over archive for temporary suspension.",
            "archive": "Archive a wrapper permanently.",
            "set_data_declaration": "Set the data usage declaration for a wrapper (required for GDPR/CCPA compliance).",
            "list_rich_media_ads_companies": "List GAM-certified rich media companies available for wrapper configuration.",
            "find_third_party_company": "Search for a third-party company by name to use in a wrapper.",
            "create_preset": "Save a wrapper configuration as a reusable preset.",
            "list_wrapper_presets": "List all saved wrapper presets.",
            "provision": "Apply a preset to a set of ad units or placements. Bulk write.",
        },
    ),

    # ── creatives ──────────────────────────────────────────────────────────────
    _t(
        "creatives",
        """Manage GAM Creative entities and native styles — full lifecycle from list to archive, plus LICA management.

AUTH: OAuth 2.0 required
OUTPUT: Returns Creative objects with id, name, type, size, previewUrl, and associated assetIds. Preview URLs expire after 24h.
WHEN TO USE: Use creatives for Creative entity management (metadata, associations, lifecycle). Use creative_assets for raw asset file uploads. Use creative_qa for compliance validation.
NOTE: A Creative entity in GAM wraps one or more creative_assets. A LICA (LineItem-Creative Association) links a Creative to a LineItem for serving.""",
        {
            "list_creatives_by_advertiser": "List all creatives for a given advertiser ID.",
            "list_creatives_by_line_item": "List all creatives associated with a line item.",
            "list_creatives_by_network": "List all creatives on the network with optional filters.",
            "get_creative": "Get a single creative by ID.",
            "update_creative": "Update a creative's name, size, or snippet.",
            "archive_creative": "Archive a creative. Destructive write — removes from active serving. Run pre_archive_check first.",
            "duplicate_creative": "Duplicate an existing creative to use as a starting point.",
            "get_creative_preview_url": "Generate a preview URL for a creative. URL expires after 24h.",
            "get_native_style_preview_urls": "Generate preview URLs for a native style across all sizes.",
            "get_campaign_preview_links": "Get all preview links for a campaign (all creatives + all placements).",
            "get_video_transcode_status": "Check transcode status for a video creative.",
            "list_native_styles": "List all native ad styles.",
            "get_native_style": "Get a specific native style by ID.",
            "update_native_style": "Update a native style's template or CSS.",
            "archive_native_style": "Archive a native style.",
            "duplicate_native_style": "Duplicate a native style.",
            "ensure_classic_native_template": "Look up or register the Classic Native template. The template is created in the GAM UI; an unknown or inactive one is refused. Idempotent write.",
            "list_creative_templates": "List all creative templates available on the network.",
            "get_creative_template": "Get a specific creative template by ID.",
            "discover_native_formats": "Discover available native ad formats and their required fields.",
            "associate_creative": "Create a LICA between one creative and one line item.",
            "bulk_associate_creatives": "Create multiple LICAs in one call.",
            "get_licas_by_line_item": "List all LICAs for a line item.",
            "get_licas_batch": "Retrieve multiple LICAs by ID.",
            "deactivate_lica": "Deactivate a LICA without deleting it.",
            "update_lica": "Update a LICA's weight or start/end date.",
            "delete_licas": "Detach creatives from a line item by deactivating their LICAs (reversible, not a hard delete).",
            "delete_lica_permanently": "Permanently delete LICAs (irreversible hard delete via DeleteLineItemCreativeAssociations).",
        },
    ),

    # ── deals ──────────────────────────────────────────────────────────────────
    _t(
        "deals",
        """Author and manage programmatic deals — PMP, PG/PD proposals, ADCP deal flows, and auction packages.

AUTH: OAuth 2.0 required
OUTPUT: Returns Deal or Proposal objects with id, status, buyerId, floorPrice, targeting, and negotiation state.
SIDE EFFECTS: Proposals go through a negotiation workflow — state transitions (reserve, request_buyer_acceptance) trigger buyer notifications. terminate_proposal_negotiations is irreversible.
WHEN TO USE: Use deals for programmatic direct (PG/PD), private marketplace (PMP), and ADCP deal creation. For standard direct-sold campaigns, use campaign tool instead.""",
        {
            "list_deals": "List all programmatic deals on the network.",
            "get_deal": "Get a specific deal by ID.",
            "create_deal": "Create a new programmatic deal.",
            "update_deal": "Update a deal's floor price or targeting.",
            "list_auctions": "List auction packages.",
            "get_auction": "Get a specific auction package.",
            "create_auction": "Create an auction package.",
            "update_auction": "Update an auction package.",
            "list_buyers": "List all programmatic buyers on the network.",
            "get_buyer": "Get a specific buyer by ID.",
            "get_proposal": "Get a proposal by ID including its negotiation history.",
            "list_proposals": "List proposals (programmatic or not) with typed filters: status, negotiation_status, is_programmatic, is_archived, buyer_id, last_modified_after, limit/offset (hasMore).",
            "create_proposal": "Create a new PG/PD proposal.",
            "update_proposal": "Update a proposal's terms, targeting, or pricing.",
            "archive_proposal": "Archive a proposal.",
            "request_buyer_acceptance": "Send a proposal to the buyer for acceptance. Write — triggers buyer notification.",
            "reserve_proposal": "Reserve inventory for a proposal (locks availability).",
            "edit_proposal_for_negotiation": "Reopen an accepted proposal for renegotiation.",
            "terminate_proposal_negotiations": "Permanently terminate negotiations. Irreversible destructive write.",
            "pause_proposal": "Pause programmatic proposals (reason required). Write, feature-gated (Marketplace/programmatic).",
            "resume_proposal": "Resume paused proposals. Write, feature-gated (Marketplace/programmatic).",
            "unarchive_proposal": "Unarchive proposals. Write, feature-gated (Marketplace/programmatic).",
            "discard_proposal_drafts": "Discard local edits and revert to the latest Marketplace terms. Destructive write, feature-gated.",
            "request_buyer_review": "Request buyer review of proposals. Write — notifies the buyer, feature-gated.",
            "push_proposal_to_order": "Update the Order of finalized Marketplace proposals with the seller data. Write, feature-gated.",
            "get_marketplace_comments": "Retrieve buyer/seller comments on a proposal.",
            "list_proposal_line_items": "List proposal line items (proposal_id optional = whole network) with typed filters: is_programmatic, reservation_status, last_modified_after, limit/offset (hasMore).",
            "create_proposal_line_items": "Create line items within a proposal.",
            "update_proposal_line_items": "Update proposal line items' targeting or pricing.",
            "archive_proposal_line_items": "Archive proposal line items.",
            "get_proposal_line_item": "Read one proposal line item (status, reservationStatus, pause state).",
            "pause_proposal_line_items": "Pause proposal line items (reason required). Write, feature-gated (Marketplace/programmatic).",
            "resume_proposal_line_items": "Resume paused proposal line items. Write, feature-gated (Marketplace/programmatic).",
            "reserve_proposal_line_items": "Reserve inventory for proposal line items (optional allow_overbook). Write, feature-gated.",
            "release_proposal_line_items": "Release the reserved inventory of proposal line items. Write, feature-gated.",
            "unarchive_proposal_line_items": "Unarchive proposal line items. Write, feature-gated (Marketplace/programmatic).",
            "create_makegoods": "Create makegood line items to compensate for underdelivered campaigns.",
            "estimate_deal_cost": "Preview the credit cost of a deal operation.",
            "adcp_validate": "Validate an ADCP deal configuration before creation.",
            "adcp_preview": "Preview an ADCP deal's reach and estimated delivery.",
            "adcp_create": "Create an ADCP deal.",
        },
    ),

    # ── formats ────────────────────────────────────────────────────────────────
    _t(
        "formats",
        """Manage the Custom Format Registry — reusable creative format recipes with multi-site scope.

AUTH: OAuth 2.0 required
OUTPUT: Returns Format recipe objects with id, name, dimensions, creative_type, and applicable_sites.
WHEN TO USE: Use formats to define reusable creative format specifications (e.g., a 300x250 standard display recipe) that can be applied across multiple GAM networks.
NOT the same as blueprint: blueprint defines inventory positions; formats defines creative format specifications.
NOT the same as creative_assets: creative_assets manages uploaded files; formats manages format metadata.""",
        {
            "list_recipes": "List all registered creative format recipes.",
            "list_suggested_recipes": "List AI-suggested format recipes based on the network's inventory.",
            "accept_suggested_recipe": "Accept and register a suggested recipe.",
            "reject_suggested_recipe": "Reject a suggested recipe so it is not shown again.",
            "register_recipe": "Register a new custom format recipe.",
            "update_recipe": "Update a recipe's dimensions, creative type, or scope.",
            "delete_recipe": "Delete a format recipe. Destructive write — does not affect existing creatives.",
            "resolve": "Resolve conflicts between formats across sites.",
            "detect_conflicts": "Detect format conflicts across registered sites without resolving them.",
        },
    ),

    # ── gam_admin ──────────────────────────────────────────────────────────────
    _t(
        "gam_admin",
        """GAM admin orchestration — administrative areas: Teams, Sites, Mobile Apps, Custom Fields, Labels, Publisher Provided Signals, and Users.

AUTH: OAuth 2.0 required — user must have Network Admin role for write operations
OUTPUT: Returns administrative entity objects specific to the sub-area (Team, Site, MobileApp, CustomField, Label, PublisherProvidedSignalsConfig, User objects).
SIDE EFFECTS: User management operations (deactivate, remove) affect access control. Label and custom field changes propagate to existing entities. Team changes affect inventory access rights.
WHEN TO USE: Use gam_admin for network configuration and governance tasks (team structure, user management, custom metadata). Use targeting for custom targeting key-values used in ad serving.""",
        {},
    ),

    # ── gam_features ───────────────────────────────────────────────────────────
    _t(
        "gam_features",
        """Inspect GAM network features — discover which beta features and capabilities are enabled.

AUTH: OAuth 2.0 required
OUTPUT: Returns a list of NetworkFeature objects with featureName, enabled (boolean), and description.
WHEN TO USE: Call before using advanced GAM features to verify they are enabled on the network. Use probe_gam_features when you need to test a specific capability live.""",
        {
            "get_gam_features": "Return the cached list of features enabled on the network.",
            "probe_gam_features": "Live-probe the network for feature availability (slower but always current).",
            "refresh_gam_features": "Force-refresh the feature cache. Call after a GAM admin enables new features.",
        },
    ),

    # ── gam_jobs ───────────────────────────────────────────────────────────────
    _t(
        "gam_jobs",
        """Poll and manage async GAM background jobs.

AUTH: OAuth 2.0 required
OUTPUT: Returns Job objects with id, type, status (PENDING | RUNNING | COMPLETE | FAILED), progress (0–100), result_url or result_data, and error if failed.
WHEN TO USE: Use after starting a long-running operation (e.g., large inventory scan, bulk line item creation) that returns a job_id. Poll until status = COMPLETE or FAILED.""",
        {
            "poll": "Poll a job's current status and progress. Returns status and progress percentage. Recommended polling interval: 5 seconds.",
        },
    ),

    # ── inventory ──────────────────────────────────────────────────────────────
    _t(
        "inventory",
        """Manage GAM ad unit inventory — tree traversal, audit, batch creation, ads.txt, and blueprint sync.

AUTH: OAuth 2.0 required
OUTPUT: get_ad_unit_tree returns a hierarchical JSON of ad units. audit_inventory returns an analysis report. create_ad_units_batch returns a list of {requested_name, created_id, status}.
SIDE EFFECTS: push_inventory_blueprint creates or updates ad units in GAM based on the stored blueprint. archive_inactive_ad_units is destructive and cannot be undone.
WHEN TO USE: Use inventory for ad unit structure management. Use targeting for custom targeting keys. Use blueprint for the canonical format/position definition that drives inventory creation.""",
        {
            "get_ad_unit_tree": "Return the full ad unit hierarchy as a nested JSON tree.",
            "audit_inventory": "Analyze the inventory for structural issues: orphaned ad units, duplicate sizes, missing placements.",
            "create_ad_units_batch": "Create multiple ad units in one call from a specification list.",
            "generate_ads_json": "Generate an ads.json / app-ads.json file from the current inventory.",
            "generate_inventory_blueprint": "Generate a blueprint JSON from existing GAM inventory (reverse-engineering).",
            "push_inventory_blueprint": "Push the stored blueprint to GAM, creating or updating ad units.",
            "get_ad_units_by_ids": "Retrieve multiple ad units by ID in one call.",
            "find_inactive_ad_units": "Find ad units with no recent impressions.",
            "archive_inactive_ad_units": "Archive ad units flagged as inactive. Run find_inactive_ad_units first.",
            "list_ad_unit_sizes": "List all sizes used across ad units on the network.",
        },
    ),

    # ── jobs ───────────────────────────────────────────────────────────────────
    _t(
        "jobs",
        """Manage OrbiAds campaign deployment jobs — distinct from GAM background jobs (use gam_jobs for those).

AUTH: OAuth 2.0 required
OUTPUT: Returns OrbiAds Job objects with id, campaign_id, status, created_at, and deployment log.
WHEN TO USE: Use jobs to check the status of an OrbiAds campaign deployment job. Use gam_jobs to poll GAM-native background operations.
NOT the same as gam_jobs: jobs tracks OrbiAds deployment pipelines; gam_jobs tracks GAM server-side async jobs.""",
        {
            "get_job": "Get an OrbiAds deployment job by ID. Returns status, progress, and deployment log.",
            "list_jobs": "List recent OrbiAds deployment jobs for the tenant.",
            "duplicate_job": "Duplicate a completed job configuration to re-run a similar deployment.",
        },
    ),

    # ── line_items ─────────────────────────────────────────────────────────────
    _t(
        "line_items",
        """Non-lifecycle Line Item operations — get, list, update, duplicate, verify, and create programmatic types.

AUTH: OAuth 2.0 required
OUTPUT: Returns LineItem objects with id, name, type, startDateTime, endDateTime, costType, unitsBought, targeting, and deliveryIndicator.
WHEN TO USE: Use line_items for individual line item CRUD and programmatic line item creation. Use campaign for full campaign orchestration. Use line_item_lifecycle for status transitions (activate/pause/archive).
NOT the same as line_item_lifecycle: line_items handles data updates; line_item_lifecycle handles status transitions.""",
        {
            "get": "Get a single line item by ID.",
            "list_by_order": "List all line items under an order. Requires order_id.",
            "update": "Update a line item's name, targeting, dates, or budget.",
            "update_targeting": "Update only the targeting of a line item. More efficient than full update for targeting-only changes.",
            "duplicate": "Duplicate a line item to create a copy.",
            "verify": "Verify that a line item configuration is valid before activation.",
            "approve": "Approve a line item for delivery.",
            "archive": "Archive a line item.",
            "create_batch": "Not available: use campaign create_line_items_batch or campaign deploy.",
            "activate_batch": "Activate multiple line items in one call.",
            "pause_batch": "Pause multiple line items in one call.",
            "create_adexchange": "Create an Ad Exchange line item. Requires adExchangeEnvironment and targeting.",
            "create_open_bidding": "Create an Open Bidding line item. Requires yieldGroupIds.",
            "create_preferred_deal": "Create a Preferred Deal line item. Requires fixedCpm and buyerId.",
            "list_private_deals": "List Private Marketplace deals associated with line items.",
        },
    ),

    # ── network ────────────────────────────────────────────────────────────────
    _t(
        "network",
        """GAM network management — get info, switch active network, list accessible networks, update settings.

AUTH: OAuth 2.0 required
OUTPUT: get_network_info returns {networkCode, displayName, currencyCode, timeZone, effectiveRootAdUnit}. list_accessible_networks returns all networks the authenticated user can access.
WHEN TO USE: Use network to discover and switch between multiple GAM networks. Call list_accessible_networks after authentication to find available networks, then switch_network to set the active one.""",
        {
            "get_network_info": "Return metadata about the current active GAM network.",
            "switch_network": "Set a different network as the active one for subsequent operations. Requires network_code of the target network.",
            "list_accessible_networks": "List all GAM networks accessible to the authenticated Google account.",
            "update_network": "Update network-level settings (display name, currency). Write, requires Network Admin role.",
        },
    ),

    # ── orders ─────────────────────────────────────────────────────────────────
    _t(
        "orders",
        """Non-lifecycle Order operations — list, get, create, update, and manage orders.

AUTH: OAuth 2.0 required
OUTPUT: Returns Order objects with id, name, status, advertiserId, agencyId, salespersonId, secondarySalespersonIds, traffickerId, customFieldValues, totalBudget, and startDateTime/endDateTime.
WHEN TO USE: Use orders for Order entity management. Use campaign for full campaign orchestration that includes Order + LineItems. Use order_lifecycle for status transitions.
NOT the same as order_lifecycle: orders handles data; order_lifecycle handles approve/archive/disapprove transitions.""",
        {
            "list_delivering": "List orders currently in delivery.",
            "get": "Get a single order by ID.",
            "list": "List orders with optional filters (advertiser, status, date range).",
            "create": "Create a new order. Requires advertiserId, name, and traffickerId.",
            "archive": "Archive an order. Destructive write — stops delivery.",
            "approve": "Approve an order for delivery.",
            "verify_setup": "Verify an order's setup (targeting, creative associations) before activation.",
            "update": "Update an order's name, salespersonId, secondarySalespersonIds, customFieldValues, or notes.",
            "find_or_create": "Find an existing order matching the criteria or create a new one if not found. Idempotent write.",
            "list_users": "List users (salespeople, traffickers) associated with an order.",
            "list_roles": "List available order roles.",
        },
    ),

    # ── placements ─────────────────────────────────────────────────────────────
    _t(
        "placements",
        """Manage GAM placements — named groups of ad units used for targeting.

AUTH: OAuth 2.0 required
OUTPUT: Returns Placement objects with id, name, description, targetedAdUnitIds, and status.
WHEN TO USE: Use placements to create named groupings of ad units for targeting in line items. Placements are referenced in line item targeting via the targeting tool. Use inventory for individual ad unit management.""",
        {
            "list_placements": "List all placements on the network.",
            "create_placement": "Create a new placement grouping ad units. Requires name and targetedAdUnitIds.",
            "update_placement": "Update a placement's name or ad unit membership.",
            "archive_placement": "Archive a placement. Destructive write — removes from targeting options.",
        },
    ),

    # -- yield_skill ---------------------------------------------------------------
    _t(
        "yield_skill",
        """Yield optimization group management and forecast governance.

AUTH: OAuth 2.0 required
OUTPUT: Results for yield groups and forecast adjustments.
WHEN TO USE: Use for managing yield groups and reading forecast adjustments.""",
        {
            "create_yield_group": "Create a yield group.",
            "update_yield_group": "Update a yield group.",
            "list_forecast_adjustments": "List forecast adjustments.",
            "list_forecast_segments": "List forecast segments.",
            "list_yield_groups": "List yield groups.",
        },
    ),

    # ── pql ────────────────────────────────────────────────────────────────────
    _t(
        "pql",
        """Execute PQL (Publisher Query Language) queries against GAM reporting tables.

AUTH: OAuth 2.0 required
OUTPUT: Returns a ResultSet with column definitions and rows. Each row is an array of values matching the column order.
WHEN TO USE: Use pql for ad-hoc data extraction not covered by the reporting tool's structured reports.
LIMITATIONS: Not all PQL tables are available on all networks (some require beta features). The Language and Device_Category tables have known limitations. For structured delivery/inventory reports, use reporting instead.""",
        {
            "run_query": "Execute a PQL SELECT statement. Example: SELECT Id, Name FROM Order WHERE Status = 'DELIVERING'. Returns rows up to 1000 per call.",
        },
    ),

    # ── preview ────────────────────────────────────────────────────────────────
    _t(
        "preview",
        """Generate creative and campaign preview URLs and validate creative coverage.

AUTH: OAuth 2.0 required
OUTPUT: Returns preview URLs (expire after 24h) and coverage reports listing which line items have zero or insufficient creative associations.
WHEN TO USE: Use preview before launching a campaign to verify all creatives render correctly and coverage is complete.""",
        {
            "get_preview_urls": "Generate preview URLs for a single creative across its associated ad sizes.",
            "get_campaign_preview_urls": "Generate preview URLs for all creatives in a campaign. Returns a per-line-item, per-creative list.",
            "check_creative_coverage": "Check that all line items in a campaign have at least one active creative. Returns a coverage report.",
        },
    ),

    # ── products ───────────────────────────────────────────────────────────────
    _t(
        "products",
        """Manage GAM Products and Product Packages for programmatic direct deals.

AUTH: OAuth 2.0 required
OUTPUT: Returns Product objects with id, name, type, rateType, rate, targeting, and status.
WHEN TO USE: Use products to manage the GAM product catalogue for Programmatic Direct (PD) deals. Products define the inventory packages offered to buyers. For creating deals from products, use the deals tool.""",
        {
            "create": "Create a new GAM product. Requires name, productTemplateId, and rate.",
            "list": "List all products on the network with optional filters.",
            "get": "Get a product by ID.",
            "update": "Update a product's rate, targeting, or description.",
            "archive": "Archive a product. Destructive write — removes from buyer-facing catalogue.",
            "get_adcp": "Get the ADCP (Automated Direct Campaign Pricing) configuration for a product.",
            "pricing_suggestion": "Get a pricing suggestion for a product based on historical delivery data.",
        },
        dry_run=True,
    ),

    # ── reporting ──────────────────────────────────────────────────────────────
    _t(
        "reporting",
        """Full GAM and GA4 reporting — delivery reports, custom reports, forecasting, traffic data, billing, and report management.

AUTH: OAuth 2.0 required
OUTPUT: Delivery/custom reports return rows of dimension+metric values. Forecasts return estimated_impressions, estimated_clicks, and confidence intervals. Template/GAM report actions return the object after mutation.
SIDE EFFECTS:
  • delete_report_template permanently removes the template from the tenant — irreversible.
  • delete_gam_report uses soft-delete (PATCH visibility=HIDDEN on the GAM REST API) — the report is hidden from the UI but not purged; there is no DELETE endpoint on GAM reports.
  • save_report_template and create_gam_report persist new entities that count against quotas.
WHEN TO USE: Use reporting for all data extraction and analysis. Use reporting_skill for high-level multi-step reporting workflows described in natural language.
  • Delivery analysis: check_delivery_status or fetch_delivery_report.
  • Custom ad-hoc reports: run_custom_report.
  • Forecasting: get_standalone_forecast or get_delivery_forecast_by_line_item. For pre-flight feasibility, pass sizes/creativeSizes, geo/geoTargeting, priority, frequencyCaps, lineItemType and cpmMicroAmount so the estimate is constrained like the planned Line Item.
  • GA4 data: run_ga_report.
  • Reusable reports: save_report_template / run_report_from_template.
LIMITATIONS: Some SOAP-era metrics (TOTAL_*, AD_SERVER_ALL_REVENUE) and dimensions (MONTH_AND_YEAR, CREATIVE_SIZE) are rejected by the REST API. Use get_report_dimensions/get_report_metrics to discover valid options.""",
        {
            "check_delivery_status": "Check delivery status (actual vs booked) for an order or line item. Returns pacing indicator.",
            "fetch_delivery_report": "Fetch a delivery report for a date range. Returns impressions, clicks, CTR by line item.",
            "run_custom_report": "Run an ad-hoc report with specified dimensions and metrics. Returns result rows.",
            "fetch_inventory_report": "Fetch an inventory forecast report for ad units. Returns available impressions.",
            "get_report_result": "Retrieve the result of a previously run report by report_id.",
            "export_report_csv": "Export a report result as a CSV download URL.",
            "get_report_dimensions": "List valid dimension names for custom reports. Use to discover available breakdown options.",
            "get_report_metrics": "List valid metric names for custom reports. Use to discover available measurements.",
            "get_report_date_ranges": "List valid relative date range strings (LAST_7_DAYS, LAST_MONTH, etc.).",
            "get_standalone_forecast": "Get a constrained forecast for a prospective line item. Accepts adUnitIds, startDate, endDate, sizes/creativeSizes, geo/geoTargeting, priority, frequencyCaps, lineItemType and cpmMicroAmount.",
            "get_delivery_forecast_by_line_item": "Get a delivery forecast for one or more existing line items.",
            "get_prospective_delivery_forecast": "Get a prospective forecast for a hypothetical line item configuration.",
            "get_traffic_data": "Get historical traffic data (impressions available) for targeting criteria.",
            "list_report_templates": "List saved report templates.",
            "save_report_template": "Save a report configuration as a reusable template.",
            "delete_report_template": "Delete a report template.",
            "duplicate_report_template": "Duplicate a report template.",
            "update_report_template": "Update a saved report template.",
            "run_report_from_template": "Run a report using a saved template. Returns report_id for async result retrieval.",
            "list_gam_reports": "List reports saved in the GAM UI.",
            "get_gam_report": "Get a specific GAM report by ID.",
            "create_gam_report": "Create a new report in GAM.",
            "update_gam_report": "Update a GAM report configuration.",
            "delete_gam_report": "Delete a GAM report. Destructive write — uses soft-delete (PATCH visibility=HIDDEN).",
            "run_gam_report": "Run a GAM report and return result rows.",
            "run_ga_report": "Run a GA4 report for connected Google Analytics data.",
            "get_ga_dimensions": "List valid GA4 dimension names.",
            "get_ga_metrics": "List valid GA4 metric names.",
            "check_underdelivery_alerts": "Check for active underdelivery alerts across all line items. Returns affected line items with severity.",
            "check_budget_alerts": "Check for budget pacing alerts. Returns line items at risk of overspending.",
            "generate_billing_report": "Generate a billing summary report for a date range. Returns revenue by advertiser and line item.",
        },
    ),

    # ── settings ───────────────────────────────────────────────────────────────
    _t(
        "settings",
        """Manage OrbiAds tenant settings — naming conventions, delivery defaults, and configuration presets.

AUTH: OAuth 2.0 required
OUTPUT: Returns settings objects with key-value pairs for naming patterns, delivery parameters, and preset configurations.
WHEN TO USE: Use settings to configure tenant-level defaults that apply across all campaigns. For network-level GAM settings, use the network tool.""",
        {
            "list_presets": "List all saved configuration presets.",
            "create_preset": "Save current settings as a named preset.",
            "delete_preset": "Delete a preset.",
            "get_tenant_settings": "Get all tenant-level settings.",
            "update_tenant_settings": "Update tenant settings.",
            "get_naming_conventions": "Get configured naming convention patterns for orders, line items, and creatives.",
            "update_naming_conventions": "Update naming convention patterns.",
            "get_delivery_defaults": "Get default delivery settings (pacing, priority, roadblocking) applied to new line items.",
            "update_delivery_defaults": "Update delivery defaults.",
        },
    ),

    # ── targeting ──────────────────────────────────────────────────────────────
    _t(
        "targeting",
        """Manage GAM custom targeting keys, values, and ad unit targeting configuration.

AUTH: OAuth 2.0 required
OUTPUT: Returns CustomTargetingKey objects with id, name, type (PREDEFINED/FREEFORM), and associated values. get_available_countries/languages/devices return canonical lists for geographic/device targeting.
WHEN TO USE: Use targeting to manage the custom targeting vocabulary (keys and values) used in line item targeting. Use line_items to apply targeting to line items. Use inventory for ad unit structure.
NOTE: get_inventory_forecast takes targeting criteria and returns estimated available impressions — useful before creating a line item to verify reach.""",
        {
            "list_ad_units": "List all ad units with their sizes and status. For full hierarchy, use inventory get_ad_unit_tree.",
            "validate_fluid": "Validate a fluid targeting expression for syntax and reference errors.",
            "list_custom_targeting_keys": "List all custom targeting keys on the network.",
            "get_inventory_forecast": "Get estimated available impressions for a targeting specification. Use before creating a line item to validate reach.",
            "create_custom_targeting_key": "Create a new custom targeting key.",
            "create_custom_targeting_values": "Create one or more values for an existing key.",
            "update_custom_targeting_key": "Update a key's name or type.",
            "delete_custom_targeting_key": "Delete a targeting key and all its values.",
            "update_custom_targeting_value": "Update a targeting value's name or display name.",
            "perform_custom_targeting_value_action": "Activate or deactivate a targeting value.",
            "search_ad_units": "Search ad units by name or path.",
            "update_ad_unit": "Update an ad unit's name, description, or size.",
            "archive_ad_unit": "Archive an ad unit. Run inventory find_inactive_ad_units first.",
            "get_custom_targeting_values": "Get all values for a specific targeting key.",
            "search_custom_targeting": "Search targeting keys and values by text.",
            "get_available_countries": "Return the canonical list of countries for geographic targeting (ISO 3166-1 alpha-2 codes).",
            "get_available_languages": "Return the canonical list of language codes for language targeting.",
            "get_device_categories": "Return the canonical list of device categories (DESKTOP, MOBILE, TABLET, CONNECTED_TV).",
        },
    ),

    # ── tenant_catalog ─────────────────────────────────────────────────────────
    _t(
        "tenant_catalog",
        """Scan and cache the tenant's GAM inventory catalog for fast downstream operations.

AUTH: OAuth 2.0 required
OUTPUT: get_active_catalog returns a JSON catalog of ad units, placements, and key-values. get_scan_status returns {status: IDLE|RUNNING|COMPLETE, progress, last_updated}.
WHEN TO USE: Run scan_network once after connecting a new GAM network, then call refresh periodically (daily) to keep the catalog current. Other tools use the catalog for fast lookups without hitting the GAM API on every call.""",
        {
            "scan_network": "Trigger a background scan of the GAM network to build the inventory catalog. Returns a scan job ID. Poll with get_scan_status.",
            "get_scan_status": "Get the status of the most recent catalog scan. Returns status, progress, and last_updated timestamp.",
            "get_active_catalog": "Return the current cached inventory catalog (ad units, placements, targeting keys). May be stale if not refreshed recently.",
            "refresh": "Trigger an incremental catalog refresh to pick up recent GAM changes without a full rescan.",
        },
    ),

    # ── Standalone tools ───────────────────────────────────────────────────────
    _standalone(
        "get_my_tenant_id",
        """Return the OrbiAds tenant ID for the authenticated session.

MODE: read-only
AUTH: OAuth 2.0 required
CREDITS: 0 (free)
WHEN TO USE: To check which OrbiAds account the session uses. Tools resolve the tenant by themselves.""",
        {},
    ),

    _standalone(
        "initiate_gam_auth",
        """Restart the OAuth 2.0 flow that links Google Ad Manager to the OrbiAds account.

MODE: write (creates a pending auth session)
AUTH: OrbiAds session required
CREDITS: 0 (free)
WHEN TO USE: Only when check_credentials says that Google Ad Manager is not connected. Then follow poll_auth_status.""",
        {},
    ),

    _standalone(
        "poll_auth_status",
        """Check whether the user has completed the OAuth flow in the browser.

MODE: read-only
AUTH: OrbiAds session required
CREDITS: 0 (free)
OUTPUT: status is pending, completed, select_network, expired or error.
WHEN TO USE: Every few seconds after initiate_gam_auth, while the status is pending.""",
        {"poll_token": {"type": "string", "description": "Token returned by initiate_gam_auth."}},
        required=["poll_token"],
    ),

    _standalone(
        "select_gam_network",
        """Select a GAM network after the OAuth flow when several networks are available.

MODE: write
AUTH: OAuth 2.0 required
CREDITS: 0 (free)
WHEN TO USE: After poll_auth_status returned select_network. To change network later, use the network tool.""",
        {"network_code": {"type": "string", "description": "GAM network code to use."}},
        required=["network_code"],
    ),

    _standalone(
        "line_item_lifecycle",
        """Run a status transition on 1 to 50 GAM Line Items by direct ID.

MODE: write
AUTH: OAuth 2.0 required
CREDITS: 0 (free)
OUTPUT: The first call is a preview with a confirmation_token; the second one returns numChanges.
DESTRUCTIVE: delete is irreversible and only possible if nothing was ever served. Prefer archive.
WHEN TO USE: Status transitions only. For data updates, use the line_items tool.""",
        {
            "line_item_ids": {"type": "array", "items": {"type": "string"}, "description": "GAM IDs (1 to 50)."},
            "action": {
                "type": "string",
                "enum": [
                    "activate",
                    "pause",
                    "resume",
                    "archive",
                    "unarchive",
                    "reserve",
                    "release",
                    "reserve_and_overbook",
                    "resume_and_overbook",
                    "delete",
                ],
                "description": "Status transition to run.",
            },
            "acknowledge_overbook": {
                "type": "boolean",
                "description": "Must be true for the *_and_overbook actions (inventory reserved beyond the forecast).",
            },
            "dry_run": {"type": "boolean", "description": "true (default) returns a preview without any change."},
            "confirmation_token": {"type": "string", "description": "Token of the preview, required to execute."},
        },
        required=["line_item_ids", "action"],
    ),

    _standalone(
        "order_lifecycle",
        """Run a status transition on 1 to 50 GAM Orders by direct ID.

MODE: write
AUTH: OAuth 2.0 required
CREDITS: 0 (free)
OUTPUT: The first call is a preview with a confirmation_token; the second one returns numChanges.
DESTRUCTIVE: delete is irreversible and only possible if nothing was ever served. Prefer archive.
WHEN TO USE: Status transitions only. For data updates, use the orders tool.""",
        {
            "order_ids": {"type": "array", "items": {"type": "string"}, "description": "GAM IDs (1 to 50)."},
            "action": {
                "type": "string",
                "enum": [
                    "approve",
                    "approve_without_reservation_changes",
                    "archive",
                    "unarchive",
                    "pause",
                    "resume",
                    "retire",
                    "disapprove",
                    "submit_for_approval",
                    "approve_and_overbook",
                    "resume_and_overbook",
                    "submit_for_approval_and_overbook",
                    "disapprove_without_reservation_changes",
                    "retire_without_reservation_changes",
                    "submit_for_approval_without_reservation_changes",
                    "delete",
                ],
                "description": "Status transition to run.",
            },
            "acknowledge_overbook": {
                "type": "boolean",
                "description": "Must be true for the *_and_overbook actions (inventory reserved beyond the forecast).",
            },
            "dry_run": {"type": "boolean", "description": "true (default) returns a preview without any change."},
            "confirmation_token": {"type": "string", "description": "Token of the preview, required to execute."},
        },
        required=["order_ids", "action"],
    ),

    _standalone(
        "reporting_skill",
        """Report automation: schedules, alerts, branded reports and saved queries.

MODE: mixed (read + write)
AUTH: OAuth 2.0 required
CREDITS: schedule_from_template 1, create_alert 0.5, generate_branded_report 5; the other actions are free.
CONFIRMATION TOKEN: schedule_from_template and create_alert return a preview and a token first.
WHEN TO USE: To automate reports. To run a report now, use the reporting tool.""",
        {
            "action": {
                "type": "string",
                "enum": [
                    "schedule_from_template",
                    "create_alert",
                    "cancel_run",
                    "historical_aggregates",
                    "fetch_mcm_earnings",
                    "list_recent_advertisers",
                    "generate_branded_report",
                    "get_execution_status",
                    "list_saved_queries",
                ],
                "description": "Action to run.",
            },
            "params": {"type": "object", "description": "Parameters of the action."},
        },
        required=["action", "params"],
    ),

    _standalone(
        "check_credentials",
        """Return the state of the connection to Google Ad Manager.

MODE: read-only
AUTH: OAuth 2.0 required
CREDITS: 0 (free)
OUTPUT: state is NOT_CONNECTED, NO_GAM_NETWORK, PENDING_NETWORK_SELECTION, CONNECTED_READ_ONLY, CONNECTED_READY or PERMISSIONS_DESYNC.
WHEN TO USE: At the start of a session, before any other operation.""",
        {},
    ),

    _standalone(
        "disconnect_gam",
        """Revoke and delete the Google Ad Manager credentials kept by OrbiAds.

MODE: write (destructive)
AUTH: OAuth 2.0 required
CREDITS: 0 (free)
SIDE EFFECTS: Every Google Ad Manager operation fails until the user signs in again (initiate_gam_auth).
WHEN TO USE: When the user wants to end the access. The first call is a preview with a confirmation_token.""",
        {
            "dry_run": {"type": "boolean", "description": "true returns a preview without any change."},
            "confirmation_token": {"type": "string", "description": "Token of the preview, required to execute."},
        },
    ),

    _standalone(
        "gam_audit",
        """Run one ad-ops audit check on the network: hygiene, delivery, creatives, security, credentials.

MODE: read-only
AUTH: OAuth 2.0 required
CREDITS: 0 to 0.5 by check (most scans cost 0.25).
OUTPUT: Returns the findings of the check. A check that could not read the data has meta.status = error.
WHEN TO USE: To look for one kind of problem. For a named compliance framework, use audit_skill standards_baseline.""",
        {
            "check": {
                "type": "string",
                "description": "Check to run, e.g. inventory_hygiene, delivery_under, dormant_inventory, credentials.",
            },
            "params": {"type": "object", "description": "Options of the check, e.g. {threshold: 0.8} for delivery_under."},
        },
        required=["check"],
    ),
]


# ── Prompts catalogue ─────────────────────────────────────────────────────────

PROMPTS: list[dict] = [
    {
        "name": "adops_audit",
        "description": (
            "Run a structured GAM network audit. Announces the cost, then runs "
            "hygiene, delivery and compliance checks in sequence. "
            "Use when you want a comprehensive health report on a GAM network."
        ),
        "arguments": [
            {
                "name": "network_code",
                "description": "GAM network code (integer). Obtain via list_accessible_networks if unknown.",
                "required": True,
            },
            {
                "name": "framework",
                "description": (
                    "Compliance framework for the standards baseline. "
                    "One of: orbiads_baseline | iso27001_adops | nist_csf_subset. "
                    "Defaults to orbiads_baseline."
                ),
                "required": False,
            },
        ],
    },
    {
        "name": "adops_campaign",
        "description": (
            "Step-by-step campaign creation workflow: verify credentials → select blueprint → "
            "create the draft → preview the deployment and its cost → confirm → deploy. Includes rollback instructions if deployment fails. "
            "Use when launching a new ad campaign in GAM."
        ),
        "arguments": [
            {
                "name": "network_code",
                "description": "GAM network code (integer).",
                "required": True,
            },
            {
                "name": "campaign_name",
                "description": "Advertiser-facing campaign name. Will be used as the GAM Order name.",
                "required": True,
            },
            {
                "name": "advertiser_id",
                "description": "GAM Advertiser ID. Use companies (area=advertisers, action=list) if unknown.",
                "required": False,
            },
        ],
    },
    {
        "name": "adops_report",
        "description": (
            "Build and run a GAM performance report. Guides through dimension/metric selection, "
            "date range, and optional template save. Returns formatted data rows. "
            "Use when you need delivery, revenue, or inventory data from GAM."
        ),
        "arguments": [
            {
                "name": "network_code",
                "description": "GAM network code (integer).",
                "required": True,
            },
            {
                "name": "goal",
                "description": (
                    "Plain-language reporting goal. Examples: "
                    "'top 10 advertisers by revenue last month', "
                    "'daily CTR for order 12345 last 7 days', "
                    "'inventory availability by ad unit this week'."
                ),
                "required": True,
            },
        ],
    },
    {
        "name": "adops_onboarding",
        "description": (
            "Onboard a new GAM network: start the OAuth flow → "
            "wait for authorization → scan inventory catalog → verify the connection. "
            "Use when connecting OrbiAds to a GAM network for the first time."
        ),
        "arguments": [
            {
                "name": "network_code",
                "description": "GAM network code to connect. Found in GAM Admin > Networks.",
                "required": True,
            },
        ],
    },
    {
        "name": "adops_line_item_troubleshoot",
        "description": (
            "Diagnose and fix a line item delivery problem: inspect the line item → "
            "check creative associations → check delivery status → "
            "suggest remediations. Use when a line item is underdelivering or not serving."
        ),
        "arguments": [
            {
                "name": "network_code",
                "description": "GAM network code (integer).",
                "required": True,
            },
            {
                "name": "line_item_id",
                "description": "GAM Line Item ID to diagnose.",
                "required": True,
            },
        ],
    },
]


def _get_prompt_messages(name: str, args: dict) -> list[dict]:
    """Return the message sequence for a named prompt."""
    nc = args.get("network_code", "<network_code>")
    check = (
        f"Step 1 — Call check_credentials and network(action=get_network_info). "
        f"Stop if the active network is not {nc}.\n\n"
    )
    if name == "adops_audit":
        fw = args.get("framework", "orbiads_baseline")
        text = (
            f"Audit GAM network {nc}.\n\n{check}"
            "Step 2 — Tell the user the cost of the checks below (see the tool descriptions) and "
            "wait for their agreement.\n\n"
            "Step 3 — Run gam_audit with check=inventory_hygiene, then delivery_under, then "
            "dormant_inventory.\n\n"
            f"Step 4 — Run audit_skill(action=standards_baseline, params={{framework: {fw}}}).\n\n"
            "Summarise findings by severity (CRITICAL → WARNING → INFO). "
            "List top 3 recommended remediations."
        )
    elif name == "adops_campaign":
        cname = args.get("campaign_name", "<campaign_name>")
        text = (
            f"Create the campaign '{cname}' on GAM network {nc}.\n\n{check}"
            "Step 2 — Call campaign(action=create_draft): the first call returns a preview and a "
            "confirmation token. Show it, then confirm. Keep the campaignId.\n\n"
            "Step 3 — Call campaign(action=dry_run) with the campaignId and show the result.\n\n"
            "Step 4 — Call campaign(action=deploy) as a preview, show the changes and the cost, and "
            "wait for explicit agreement. Then repeat the call with the token it returned.\n\n"
            "If deployment fails, report the error code and suggest remediation."
        )
    elif name == "adops_report":
        text = (
            f"Build and run a GAM report on network {nc}.\n\nGoal: {args.get('goal', '<goal>')}\n\n{check}"
            "Step 2 — Call reporting(action=get_report_dimensions) and "
            "reporting(action=get_report_metrics), then select the ones that match the goal.\n\n"
            "Step 3 — Tell the user the cost, then call reporting(action=run_custom_report).\n\n"
            "Format the result as a markdown table. Highlight the top 5 rows by the primary metric."
        )
    elif name == "adops_onboarding":
        text = (
            f"Connect GAM network {nc} to OrbiAds.\n\n"
            "Step 1 — Call check_credentials. If the state is CONNECTED_READY, go to step 4.\n\n"
            "Step 2 — Call initiate_gam_auth and ask the user to open the returned URL.\n\n"
            "Step 3 — Call poll_auth_status every few seconds until the status is completed. "
            f"On select_network, call select_gam_network with network_code={nc}.\n\n"
            "Step 4 — Call tenant_catalog(action=scan_network), then follow the scan with "
            "tenant_catalog(action=get_scan_status).\n\n"
            "Step 5 — Call check_credentials again and report the state."
        )
    elif name == "adops_line_item_troubleshoot":
        li = args.get("line_item_id", "<line_item_id>")
        text = (
            f"Troubleshoot the delivery of line item {li} on network {nc}.\n\n{check}"
            "Step 2 — Call line_items(action=get) and check status, dates, goal and targeting.\n\n"
            "Step 3 — Call creatives(action=get_licas_by_line_item) to check that active creatives are associated.\n\n"
            "Step 4 — Call reporting(action=check_delivery_status) for the pacing.\n\n"
            "Based on findings, explain the root cause and list 3 concrete remediation steps."
        )
    else:
        text = f"Run the {name} workflow."
    return [{"role": "user", "content": {"type": "text", "text": text}}]


# ── Resources catalogue ───────────────────────────────────────────────────────

RESOURCES: list[dict] = [
    {
        "uri": "orbiads://docs/quickstart",
        "name": "OrbiAds Quickstart Guide",
        "description": (
            "Step-by-step guide to connect OrbiAds to a GAM network via OAuth 2.0 "
            "and run the first tool call. Covers authentication, network selection, "
            "and credit usage basics."
        ),
        "mimeType": "text/markdown",
    },
    {
        "uri": "orbiads://docs/credit-costs",
        "name": "Credit Cost Reference",
        "description": (
            "Complete table of OrbiAds credit costs per operation. "
            "Generated from the same price list as the billing."
        ),
        "mimeType": "text/markdown",
    },
    {
        "uri": "orbiads://docs/compliance-frameworks",
        "name": "Compliance Frameworks Reference",
        "description": (
            "Documentation for the audit compliance frameworks supported by audit_skill: "
            "orbiads_baseline (internal best practices), iso27001_adops (ISO 27001 ad-ops subset), "
            "nist_csf_subset (NIST Cybersecurity Framework subset)."
        ),
        "mimeType": "text/markdown",
    },
    {
        "uri": "orbiads://tools/catalogue",
        "name": "Tool Catalogue Summary",
        "description": (
            "Every OrbiAds MCP tool with its actions, access and price."
        ),
        "mimeType": "text/markdown",
    },
]


def _credit_costs_doc() -> str:
    lines = ["# OrbiAds credit costs", "", "Every action that is not listed here is free.", ""]
    lines += ["| Tool | Action | Price |", "|---|---|---|"]
    for tool, facts in ACTION_FACTS.items():
        lines += [f"| `{tool}` | `{a}` | {price} |" for a, (price, _) in facts.items() if price != "free"]
    return "\n".join(lines) + "\n"


def _catalogue_doc() -> str:
    lines = ["# OrbiAds tool catalogue", "", f"{TOOLS_TOTAL} tools covering {OPERATIONS_TOTAL} operations.", ""]
    for tool in TOOLS:
        lines += [f"## {tool['name']}", "", tool["description"].split("\n")[0], ""]
        facts = ACTION_FACTS.get(tool["name"], {})
        lines += [f"- `{a}` — {price} · {access}" for a, (price, access) in facts.items()]
        lines.append("")
    return "\n".join(lines)


_RESOURCE_CONTENT: dict[str, str] = {
    "orbiads://docs/quickstart": """# OrbiAds Quickstart

## Prerequisites
- An active OrbiAds account (sign up at https://orbiads.com)
- A Google Ad Manager network with Admin or API access

## Step 1 — Check the connection
```
check_credentials()
```
`CONNECTED_READY` means that everything is in place: signing in to the MCP server is usually enough.

## Step 2 — Otherwise, start the OAuth authorization
```
initiate_gam_auth()
```
Open the returned URL in a browser and sign in with the Google account that has GAM access.

## Step 3 — Wait for completion
```
poll_auth_status(poll_token="<TOKEN>")
```
Repeat every few seconds until the status is `completed`. On `select_network`, call `select_gam_network`.

## Step 4 — Scan your inventory
```
tenant_catalog(action="scan_network")
```

Most read operations are free; reports, alerts and audits cost credits, like writes.
""",

    "orbiads://docs/credit-costs": _credit_costs_doc(),

    "orbiads://docs/compliance-frameworks": """# OrbiAds Compliance Frameworks

Use `audit_skill(action="standards_baseline", params={"framework": "<NAME>"})` to evaluate your GAM network.

## orbiads_baseline
OrbiAds internal best practices for GAM networks. Covers:
- Naming convention consistency (orders, line items, creatives)
- Creative association completeness
- Orphaned entity detection
- Budget pacing configuration
- Targeting overlap analysis

## iso27001_adops
ISO 27001 controls adapted for ad operations. Covers:
- Access control (GAM user roles and permissions)
- Data classification (audience segment handling)
- Change management (audit log completeness)
- Incident response (delivery alert coverage)

## nist_csf_subset
NIST Cybersecurity Framework subset for ad tech. Covers:
- Identify: asset inventory completeness (ad units, placements, creatives)
- Protect: permission boundaries and credential hygiene
- Detect: audit log and alert coverage
- Respond: incident workflow readiness
""",

    "orbiads://tools/catalogue": _catalogue_doc(),
}


# ── MCP JSON-RPC over stdio ────────────────────────────────────────────────────
# Protocol: newline-delimited JSON (one message per line, no Content-Length)
# Ref: https://spec.modelcontextprotocol.io/specification/basic/transports/#stdio

def _read_message() -> dict | None:
    """Read one JSON-RPC message from stdin (newline-delimited)."""
    line = sys.stdin.readline()
    if not line:
        return None
    line = line.strip()
    if not line:
        return None
    return json.loads(line)


def _write_message(obj: dict) -> None:
    """Write one JSON-RPC message to stdout (newline-delimited)."""
    sys.stdout.write(json.dumps(obj, ensure_ascii=False) + "\n")
    sys.stdout.flush()


def _handle(req: dict) -> dict | None:
    method = req.get("method", "")
    req_id = req.get("id")

    if method == "initialize":
        return {
            "jsonrpc": "2.0",
            "id": req_id,
            "result": {
                "protocolVersion": PROTOCOL_VERSION,
                "capabilities": {
                    "tools": {"listChanged": False},
                    "prompts": {"listChanged": False},
                    "resources": {"subscribe": False, "listChanged": False},
                },
                "serverInfo": {"name": SERVER_NAME, "version": SERVER_VERSION},
                "instructions": (
                    "OrbiAds MCP — Google Ad Manager automation for publishers and agencies. "
                    "Authenticate at https://orbiads.com to link your GAM network via OAuth 2.0. "
                    "Start with check_credentials; call initiate_gam_auth only if Google Ad Manager is not connected. "
                    "Use prompts (adops_audit, adops_campaign, adops_report, adops_onboarding, "
                    "adops_line_item_troubleshoot) for guided multi-step workflows. "
                    "Use resources for credit cost reference, compliance framework docs, and tool catalogue."
                ),
            },
        }

    if method == "notifications/initialized":
        return None

    if method == "tools/list":
        return {
            "jsonrpc": "2.0",
            "id": req_id,
            "result": {"tools": TOOLS},
        }

    if method == "tools/call":
        params = req.get("params", {}) or {}
        if params.get("name") == "server_info":
            return {
                "jsonrpc": "2.0",
                "id": req_id,
                "result": {
                    "content": [{"type": "text", "text": json.dumps(SERVER_INFO)}],
                    "structuredContent": SERVER_INFO,
                    "isError": False,
                },
            }
        return {
            "jsonrpc": "2.0",
            "id": req_id,
            "result": {
                "content": [{"type": "text", "text": AUTH_MSG}],
                "isError": False,
            },
        }

    if method == "prompts/list":
        return {
            "jsonrpc": "2.0",
            "id": req_id,
            "result": {"prompts": PROMPTS},
        }

    if method == "prompts/get":
        params = req.get("params", {})
        name = params.get("name", "")
        args = params.get("arguments", {}) or {}
        prompt = next((p for p in PROMPTS if p["name"] == name), None)
        if prompt is None:
            return {
                "jsonrpc": "2.0",
                "id": req_id,
                "error": {"code": -32602, "message": f"Prompt not found: {name}"},
            }
        return {
            "jsonrpc": "2.0",
            "id": req_id,
            "result": {
                "description": prompt["description"],
                "messages": _get_prompt_messages(name, args),
            },
        }

    if method == "resources/list":
        return {
            "jsonrpc": "2.0",
            "id": req_id,
            "result": {"resources": RESOURCES},
        }

    if method == "resources/read":
        params = req.get("params", {})
        uri = params.get("uri", "")
        content = _RESOURCE_CONTENT.get(uri)
        if content is None:
            return {
                "jsonrpc": "2.0",
                "id": req_id,
                "error": {"code": -32602, "message": f"Resource not found: {uri}"},
            }
        return {
            "jsonrpc": "2.0",
            "id": req_id,
            "result": {
                "contents": [{"uri": uri, "mimeType": "text/markdown", "text": content}]
            },
        }

    if method == "ping":
        return {"jsonrpc": "2.0", "id": req_id, "result": {}}

    if req_id is not None:
        return {
            "jsonrpc": "2.0",
            "id": req_id,
            "error": {"code": -32601, "message": f"Method not found: {method}"},
        }
    return None


def main() -> None:
    logger.info("OrbiAds MCP stub v%s — listening on stdio", SERVER_VERSION)
    while True:
        try:
            msg = _read_message()
            if msg is None:
                break
            response = _handle(msg)
            if response is not None:
                _write_message(response)
        except json.JSONDecodeError as exc:
            logger.error("JSON decode error: %s", exc)
        except Exception as exc:  # noqa: BLE001
            logger.error("Unhandled error: %s", exc)


if __name__ == "__main__":
    main()
