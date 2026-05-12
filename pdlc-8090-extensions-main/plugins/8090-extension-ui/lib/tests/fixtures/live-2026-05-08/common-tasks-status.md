# POST /common/tasks/status — verified live capture
#
# CRITICAL CORRECTION: this is NOT a "poll-by-task-id" endpoint as the gap
# analysis speculated. It's a "list recent task statuses since {timestamp}"
# endpoint, paginated, sortable, filtered by project + updated_from.

REQUEST:
{
  "sort_by": "updated_at",
  "sort_order": "desc",
  "page": 1,
  "page_size": 200,
  "filters": {
    "project_id": "<pid>",
    "updated_from": "2026-05-08T15:35:23.136Z"
  }
}

RESPONSE 200:
{
  "organization_id": "<org uuid>",
  "statuses": [
    {
      "updated_at": "2026-05-08T15:52:52.637791Z",
      "id": "<task uuid>",
      "name": "software_factory.common.codebase_indexing",
      "parameters": {"kwargs": {...}},
      "progress_percentage": 100,
      "progress_metadata": {"files_processed": 1, "total_files": 1, "done_indexing": true},
      "created_at": "...",
      "project_id": null,
      "status": "SUCCESS",   // SUCCESS | FAILED | RUNNING | PENDING (verify)
      "result": {...},        // task-specific
      "progress_message": "Completed indexing all 1 files",
      "organization_id": "<org uuid>"
    }
  ],
  "total_count": 2,
  "page": 1,
  "page_size": 200
}

# Use cases observed:
# - Dashboard: poll for recent codebase_indexing task progress
# - Validator: poll for theme_analysis task (likely; not directly captured)
# - Other long-running tasks (blueprint init, requirements ingestion, etc.)

# Plugin signature suggestion:
# def list_recent_task_statuses(
#     *, updated_from: datetime, sort_by: str = "updated_at",
#     sort_order: str = "desc", page: int = 1, page_size: int = 200
# ) -> dict
