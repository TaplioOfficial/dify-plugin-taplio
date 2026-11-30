"""Catalogue of the Taplio API operations exposed as Dify tools.

This file is the single source of truth: scripts/generate.py renders tools/*.yaml,
tools/*.py and the tool list of provider/taplio.yaml from it, and taplio_api/tool_base.py
uses it at run time to build each request.

Param fields:
  name      parameter name in Dify and, unless `api` is set, in the API
  where     path | query | body
  type      string | number | boolean | select (Dify parameter type)
  convert   int | ymd | list | enum_list | country_list | csv (how the value is sent)
  enum      allowed values for enum_list
"""

from __future__ import annotations

import json
from pathlib import Path

JOB_LEVELS = [
    "Ownership / Firm Leadership",
    "Executive Leadership",
    "Department Leadership",
    "People Management / Leadership",
    "Upper Mid-Level / Experienced IC",
    "Mid-Level (Individual Contributor)",
    "Entry-Level",
]
DEPARTMENTS = [
    "Sales",
    "Marketing",
    "Engineering",
    "Operations",
    "Finance / Legal / Admin",
    "Human Resources",
    "Customer service",
    "Other",
]
INDUSTRIES = [
    "Professional Services",
    "Manufacturing",
    "Financial Services",
    "Technology, Information and Media",
    "Government Administration",
    "Hospitals and Health Care",
    "Education",
    "Retail",
    "Accommodation Services",
    "Transportation, Logistics, Supply Chain and Storage",
    "Construction",
    "Administrative and Support Services",
    "Consumer Services",
    "Entertainment Providers",
    "Oil, Gas, and Mining",
    "Real Estate and Equipment Rental Services",
    "Wholesale",
    "Utilities",
    "Farming, Ranching, Forestry",
    "Holding Companies",
]
COUNTRIES: list[str] = json.loads((Path(__file__).parent / "countries.json").read_text(encoding="utf-8"))

LIST_HINT = "Separate several values with a semicolon (;)."


def P(name, label, zh, help, **extra):
    return {"name": name, "label": label, "zh": zh, "help": help, "where": "query", "type": "string", "required": False, **extra}


def LIMIT(default=10, maximum=50):
    return P("limit", "Max Results", "最大结果数", f"How many items to return, from 1 to {maximum}. Defaults to {default}.", type="number", convert="int", default=default)


CURSOR = P("cursor", "Cursor", "分页游标", "Optional. The next_cursor value from a previous call, to get the next page.")
DRAFT_ID = P("draft_id", "Draft ID", "草稿 ID", "The ID of a Taplio post draft, as returned by Create Post Draft or List Post Drafts.", where="path", required=True)
COMMENT_DRAFT_ID = P("comment_draft_id", "Comment Draft ID", "评论草稿 ID", "The ID of a Taplio comment draft, as returned by Create Comment Draft or List Comment Drafts.", where="path", required=True)
POST_URN_PATH = P("post_urn", "Post URN", "帖子 URN", "The post_urn returned by Like Post or Comment, such as urn:li:activity:7361375991576829952.", where="path", required=True)
USERNAME_PATH = P("username", "LinkedIn Username", "LinkedIn 用户名", "The public username at the end of the profile URL: jane-doe for linkedin.com/in/jane-doe.", where="path", required=True)
POST_TEXT = P("content", "Post Text", "帖子正文", "The text of the post, up to 3,000 characters.", where="body", required=True)
COMMENT_TEXT = P("content", "Comment Text", "评论正文", "The text of the comment, up to 1,250 characters.", where="body", required=True)


def OP(key, label, zh, description, zh_description, method, path, params=(), response="object", **extra):
    return {
        "key": key,
        "label": label,
        "zh": zh,
        "description": description,
        "zh_description": zh_description,
        "method": method,
        "path": path,
        "params": list(params),
        "response": response,
        **extra,
    }


OPERATIONS = [
    # ---- Post drafts
    OP("create_post_draft", "Create Post Draft", "创建帖子草稿",
       "Creates a LinkedIn post draft in Taplio. Nothing is published until the draft is scheduled or published.",
       "在 Taplio 中创建 LinkedIn 帖子草稿。草稿在排期或发布之前不会公开。",
       "POST", "/posts/drafts", [POST_TEXT]),
    OP("update_post_draft", "Update Post Draft", "更新帖子草稿",
       "Replaces the text of an existing Taplio post draft.",
       "替换现有 Taplio 帖子草稿的正文。",
       "PATCH", "/posts/drafts/{draft_id}", [DRAFT_ID, {**POST_TEXT, "help": "The new text of the post, up to 3,000 characters."}]),
    OP("get_post_draft", "Get Post Draft", "获取帖子草稿",
       "Gets a Taplio post draft by its ID.",
       "按 ID 获取 Taplio 帖子草稿。",
       "GET", "/posts/drafts/{draft_id}", [DRAFT_ID]),
    OP("list_post_drafts", "List Post Drafts", "列出帖子草稿",
       "Lists the Taplio post drafts, newest first.",
       "列出 Taplio 帖子草稿，最新的在前。",
       "GET", "/posts/drafts", [LIMIT(), CURSOR], response="list"),
    OP("delete_post_draft", "Delete Post Draft", "删除帖子草稿",
       "Deletes a Taplio post draft.",
       "删除一个 Taplio 帖子草稿。",
       "DELETE", "/posts/drafts/{draft_id}", [DRAFT_ID], response="empty"),
    OP("attach_media_to_draft", "Attach Media to Post Draft", "为草稿添加媒体",
       "Attaches an image, video, GIF or PDF to a Taplio post draft from a public URL. Taplio downloads the file itself.",
       "通过公开链接为 Taplio 帖子草稿添加图片、视频、GIF 或 PDF，由 Taplio 下载该文件。",
       "POST", "/posts/drafts/{draft_id}/upload-url", [
           DRAFT_ID,
           P("url", "Media URL", "媒体链接", "A public https URL of the image, video, GIF or PDF to attach.", where="body", required=True),
           P("document_title", "Document Title", "文档标题", "Optional. The title LinkedIn shows for a PDF. Defaults to the file name.", where="body"),
       ]),
    # ---- Scheduling and publishing
    OP("schedule_post", "Schedule Post", "排期发布",
       "Schedules a Taplio post draft. Taplio publishes it on LinkedIn at the chosen time. Requires the Starter plan or above.",
       "为 Taplio 帖子草稿排期，Taplio 会在指定时间发布到 LinkedIn。需要 Starter 及以上套餐。",
       "POST", "/posts/drafts/{draft_id}/schedule", [
           DRAFT_ID,
           P("scheduled_for", "Publish At", "发布时间", "When Taplio should publish the post, in ISO 8601 format with a time zone, such as 2026-12-01T08:00:00Z.", where="body", required=True),
       ]),
    OP("publish_post_now", "Publish Post Now", "立即发布",
       "Publishes a Taplio post draft on LinkedIn right away, under the user's name. Taplio sends it within minutes. Requires the Starter plan or above.",
       "立即以用户身份将 Taplio 帖子草稿发布到 LinkedIn，几分钟内发出。需要 Starter 及以上套餐。",
       "POST", "/posts/drafts/{draft_id}/commit", [DRAFT_ID], linkedin=True),
    OP("unschedule_post", "Unschedule Post", "取消排期",
       "Takes a scheduled post out of the Taplio queue and turns it back into a draft. Requires the Starter plan or above.",
       "将已排期的帖子移出 Taplio 队列并恢复为草稿。需要 Starter 及以上套餐。",
       "POST", "/posts/drafts/{draft_id}/unschedule", [
           {**DRAFT_ID, "label": "Scheduled Post ID", "help": "The ID of a scheduled post, as returned by Schedule Post or List Posts."},
       ]),
    # ---- Posts
    OP("get_post", "Get Post", "获取帖子",
       "Gets a scheduled or published Taplio post by its ID.",
       "按 ID 获取已排期或已发布的 Taplio 帖子。",
       "GET", "/posts/{post_id}", [
           P("post_id", "Post ID", "帖子 ID", "The ID of a scheduled post, or the urn of a published post.", where="path", required=True),
       ]),
    OP("list_posts", "List Posts", "列出帖子",
       "Lists the user's scheduled, sending or published LinkedIn posts in Taplio.",
       "列出用户在 Taplio 中已排期、发送中或已发布的 LinkedIn 帖子。",
       "GET", "/posts", [
           P("status", "Status", "状态", "Optional. Only posts with this status.", type="select",
             options=[("scheduled", "Scheduled", "已排期"), ("sending", "Sending", "发送中"), ("sent", "Published", "已发布")]),
           P("from", "From", "开始日期", "Optional. Only posts on or after this date (YYYY-MM-DD or ISO 8601). For scheduled posts it is the publish date, otherwise the creation or publish date."),
           P("to", "To", "结束日期", "Optional. Only posts on or before this date (YYYY-MM-DD or ISO 8601)."),
           LIMIT(), CURSOR,
       ], response="list"),
    # ---- Comment drafts
    OP("create_comment_draft", "Create Comment Draft", "创建评论草稿",
       "Creates a comment, or a reply to a comment, on a LinkedIn post as a Taplio draft. Nothing is posted until the draft is sent. Requires the Growth plan or above.",
       "以 Taplio 草稿的形式为 LinkedIn 帖子创建评论或回复。发送之前不会发布。需要 Growth 及以上套餐。",
       "POST", "/comments/drafts", [
           P("post_urn", "Post URN", "帖子 URN", "The LinkedIn post urn, such as urn:li:activity:7361375991576829952, as returned by Find Posts to Comment On.", where="body", required=True),
           COMMENT_TEXT,
           P("comment_id", "Reply to Comment", "回复的评论", "Optional. The comment urn to reply to, as returned by Find Comments to Reply To. Leave empty to comment on the post itself.", where="body"),
       ]),
    OP("update_comment_draft", "Update Comment Draft", "更新评论草稿",
       "Replaces the text of a Taplio comment draft that has not been sent yet. Requires the Growth plan or above.",
       "替换尚未发送的 Taplio 评论草稿的正文。需要 Growth 及以上套餐。",
       "PATCH", "/comments/drafts/{comment_draft_id}", [COMMENT_DRAFT_ID, COMMENT_TEXT]),
    OP("get_comment_draft", "Get Comment Draft", "获取评论草稿",
       "Gets a Taplio comment draft with its status: draft, pending, posted, failed or cancelled. Requires the Growth plan or above.",
       "获取 Taplio 评论草稿及其状态（draft、pending、posted、failed 或 cancelled）。需要 Growth 及以上套餐。",
       "GET", "/comments/drafts/{comment_draft_id}", [COMMENT_DRAFT_ID]),
    OP("list_comment_drafts", "List Comment Drafts", "列出评论草稿",
       "Lists the Taplio comment drafts, newest first. Requires the Growth plan or above.",
       "列出 Taplio 评论草稿，最新的在前。需要 Growth 及以上套餐。",
       "GET", "/comments/drafts", [
           P("status", "Status", "状态", "Optional. Only comment drafts with this status.", type="select",
             options=[("draft", "Draft", "草稿"), ("pending", "Queued", "排队中"), ("posted", "Posted", "已发布"), ("failed", "Failed", "失败"), ("cancelled", "Cancelled", "已取消")]),
           LIMIT(), CURSOR,
       ], response="list"),
    OP("delete_comment_draft", "Delete Comment Draft", "删除评论草稿",
       "Deletes a Taplio comment draft that has not been sent. Requires the Growth plan or above.",
       "删除尚未发送的 Taplio 评论草稿。需要 Growth 及以上套餐。",
       "DELETE", "/comments/drafts/{comment_draft_id}", [COMMENT_DRAFT_ID], response="empty"),
    OP("send_comment_draft", "Send Comment Draft", "发送评论草稿",
       "Queues a Taplio comment draft for posting. Taplio posts it on LinkedIn under the user's name minutes to hours later; it can be cancelled until then. Requires the Growth plan or above.",
       "将 Taplio 评论草稿加入发送队列。Taplio 会在几分钟到几小时内以用户身份发布到 LinkedIn，在此之前可以取消。需要 Growth 及以上套餐。",
       "POST", "/comments/drafts/{comment_draft_id}/commit", [COMMENT_DRAFT_ID], linkedin=True),
    OP("cancel_comment", "Cancel Queued Comment", "取消排队中的评论",
       "Cancels a comment that Taplio has queued but not posted yet. Requires the Growth plan or above.",
       "取消 Taplio 已排队但尚未发布的评论。需要 Growth 及以上套餐。",
       "POST", "/comments/drafts/{comment_draft_id}/cancel", [COMMENT_DRAFT_ID]),
    OP("list_posted_comments", "List Posted Comments", "列出已发布的评论",
       "Lists the comments the user posted on LinkedIn through Taplio. Requires the Growth plan or above.",
       "列出用户通过 Taplio 在 LinkedIn 上发布的评论。需要 Growth 及以上套餐。",
       "GET", "/comments", [
           P("post_urn", "Post URN", "帖子 URN", "Optional. Only comments on this post."),
           LIMIT(), CURSOR,
       ], response="list"),
    # ---- Engagement
    OP("find_posts_to_comment", "Find Posts to Comment On", "查找值得评论的帖子",
       "Finds LinkedIn posts worth engaging with: the user's own recent posts, a curated creator feed or the For You selection. Requires the Growth plan or above.",
       "查找值得互动的 LinkedIn 帖子：用户自己的近期帖子、精选创作者信息流或 For You 推荐。需要 Growth 及以上套餐。",
       "GET", "/engagement/feed", [
           P("source", "Source", "来源", "Optional. Where to look. Defaults to the user's own recent posts.", type="select",
             options=[("my_posts", "My recent posts", "我的近期帖子"), ("curated_feed", "A curated creator feed", "精选创作者信息流"), ("for_you", "My For You selection", "For You 推荐")]),
           P("feed", "Curated Feed ID", "精选信息流 ID", "Optional. Only with the curated feed source: a feed id from List Curated Feeds."),
           LIMIT(), CURSOR,
       ], response="list"),
    OP("list_curated_feeds", "List Curated Feeds", "列出精选信息流",
       "Lists the curated creator feeds available in Taplio, to use with Find Posts to Comment On.",
       "列出 Taplio 中可用的精选创作者信息流，可配合“查找值得评论的帖子”使用。",
       "GET", "/engagement/feeds", [], response="list"),
    OP("find_comments_to_reply", "Find Comments to Reply To", "查找值得回复的评论",
       "Finds comments on LinkedIn posts that are still worth a reply. The user's own comments and the ones already answered are left out. Requires the Growth plan or above.",
       "查找 LinkedIn 帖子下仍值得回复的评论，已排除用户自己的评论和已回复的评论。需要 Growth 及以上套餐。",
       "GET", "/engagement/comments", [
           P("post_ids", "Posts", "帖子", "1 to 10 LinkedIn post URLs or urns, separated by commas.", required=True, convert="csv"),
           LIMIT(), CURSOR,
       ], response="list"),
    # ---- Likes
    OP("like_post", "Like Post or Comment", "点赞帖子或评论",
       "Queues a like on a LinkedIn post or comment under the user's name. Taplio sends it shortly after; it can be cancelled until then. Requires the Growth plan or above.",
       "以用户身份为 LinkedIn 帖子或评论点赞并加入队列，稍后发送，在此之前可以取消。需要 Growth 及以上套餐。",
       "POST", "/likes", [
           P("post_urn", "Post URL or URN", "帖子链接或 URN", "The post URL (linkedin.com or lnkd.in) or its urn, such as urn:li:activity:7361375991576829952.", where="body", required=True),
       ], linkedin=True),
    OP("get_like", "Get Like", "获取点赞",
       "Gets a like queued through Taplio with its status. Requires the Growth plan or above.",
       "获取通过 Taplio 排队的点赞及其状态。需要 Growth 及以上套餐。",
       "GET", "/likes/{post_urn}", [POST_URN_PATH]),
    OP("cancel_like", "Cancel Queued Like", "取消排队中的点赞",
       "Cancels a like that Taplio has queued but not sent yet. Requires the Growth plan or above.",
       "取消 Taplio 已排队但尚未发送的点赞。需要 Growth 及以上套餐。",
       "POST", "/likes/{post_urn}/cancel", [POST_URN_PATH]),
    # ---- Connections
    OP("send_connection_request", "Send Connection Request", "发送人脉邀请",
       "Queues a LinkedIn connection request, without a note, under the user's name. Taplio sends it on the account's sending schedule; it can be cancelled until then. Requires the Pro plan.",
       "以用户身份排队发送 LinkedIn 人脉邀请（不附留言），按账户的发送计划发出，在此之前可以取消。需要 Pro 套餐。",
       "POST", "/connections", [{**USERNAME_PATH, "where": "body"}], linkedin=True),
    OP("get_connection_request", "Get Connection Request", "获取人脉邀请",
       "Gets a connection request sent through Taplio with its status. Requires the Pro plan.",
       "获取通过 Taplio 发送的人脉邀请及其状态。需要 Pro 套餐。",
       "GET", "/connections/{username}", [USERNAME_PATH]),
    OP("list_connection_requests", "List Connection Requests", "列出人脉邀请",
       "Lists the connection requests sent through Taplio, newest first. Requires the Pro plan.",
       "列出通过 Taplio 发送的人脉邀请，最新的在前。需要 Pro 套餐。",
       "GET", "/connections", [LIMIT(), CURSOR], response="list"),
    OP("cancel_connection_request", "Cancel Connection Request", "取消人脉邀请",
       "Cancels a connection request that Taplio has queued but not sent yet. Requires the Pro plan.",
       "取消 Taplio 已排队但尚未发送的人脉邀请。需要 Pro 套餐。",
       "POST", "/connections/{username}/cancel", [USERNAME_PATH]),
    # ---- Research
    OP("search_inspiration", "Search Inspiration Posts", "搜索灵感帖子",
       "Searches high-performing LinkedIn posts in the Taplio inspiration library. Each search counts toward a daily allowance (50 on Starter and the trial, 150 on Growth, 300 on Pro).",
       "在 Taplio 灵感库中搜索表现优秀的 LinkedIn 帖子。每次搜索计入每日额度（Starter 和试用 50 次，Growth 150 次，Pro 300 次）。",
       "GET", "/inspirations", [
           P("query", "Keywords", "关键词", "What the posts should be about.", required=True),
           P("author", "Author", "作者", "Optional. Only posts by this member: their linkedin.com/in/ URL or the username after /in/."),
           P("lang", "Language", "语言", "Optional. A language code such as en or fr."),
           P("min_likes", "Minimum Likes", "最少点赞数", "Optional. Only posts with at least this many likes.", type="number", convert="int"),
           P("max_days_old", "Maximum Age in Days", "最长天数", "Optional. Only posts published in the last N days, up to 365.", type="number", convert="int"),
           LIMIT(), CURSOR,
       ], response="list"),
    OP("find_leads", "Find Leads", "查找潜在客户",
       "Searches the Taplio lead database for LinkedIn profiles that match the filters. Requires the Pro plan. Each lead returned counts toward a daily allowance of 1,000 leads (100 on the free trial).",
       "在 Taplio 潜在客户数据库中搜索符合条件的 LinkedIn 个人资料。需要 Pro 套餐。每返回一条计入每日 1,000 条额度（免费试用 100 条）。",
       "GET", "/leads", [
           P("q", "Keywords", "关键词", "Optional. Up to 5 keywords separated by commas, matched in the name, headline, current company and skills."),
           P("job_title", "Job Titles", "职位", f"Optional. Current job titles, such as Head of Growth. {LIST_HINT}", convert="list"),
           P("job_level", "Seniority", "职级", f"Optional. One or more of: {'; '.join(JOB_LEVELS)}. {LIST_HINT}", convert="enum_list", enum=JOB_LEVELS),
           P("department", "Departments", "部门", f"Optional. One or more of: {'; '.join(DEPARTMENTS)}. {LIST_HINT}", convert="enum_list", enum=DEPARTMENTS),
           P("industry", "Company Industries", "公司行业", f"Optional. One or more of: {'; '.join(INDUSTRIES)}. {LIST_HINT}", convert="enum_list", enum=INDUSTRIES),
           P("country", "Countries", "国家", f"Optional. English country names, such as France or United States. {LIST_HINT}", convert="country_list"),
           P("company_name", "Company Names", "公司名称", f"Optional. Whole current company names as shown on LinkedIn. {LIST_HINT}", convert="list"),
           P("company_size_min", "Minimum Company Size", "最小公司规模", "Optional. Only leads whose current company has at least this many employees.", type="number", convert="int"),
           P("company_size_max", "Maximum Company Size", "最大公司规模", "Optional. Only leads whose current company has at most this many employees.", type="number", convert="int"),
           P("followers_min", "Minimum Followers", "最少关注者", "Optional. Only leads with at least this many LinkedIn followers.", type="number", convert="int"),
           P("followers_max", "Maximum Followers", "最多关注者", "Optional. Only leads with at most this many LinkedIn followers.", type="number", convert="int"),
           LIMIT(10, 100), CURSOR,
       ], response="list"),
    # ---- Analytics
    OP("get_account_analytics", "Get Account Analytics", "获取账户数据",
       "Gets daily LinkedIn account analytics from Taplio (impressions, likes, comments, shares, followers, connections, profile views) for a date range.",
       "从 Taplio 获取指定日期范围内的每日 LinkedIn 账户数据（曝光、点赞、评论、转发、关注者、人脉、主页浏览）。",
       "GET", "/analytics/overview", [
           P("from", "From", "开始日期", "Optional. Start date, such as 2026-11-01. Only the date part is used. Defaults to 30 days ago.", convert="ymd"),
           P("to", "To", "结束日期", "Optional. End date, such as 2026-11-30. Only the date part is used. Defaults to today.", convert="ymd"),
       ]),
    OP("get_post_analytics", "Get Post Analytics", "获取帖子数据",
       "Gets the analytics of the user's published LinkedIn posts (impressions, likes, comments, shares) for a date range.",
       "获取指定日期范围内用户已发布 LinkedIn 帖子的数据（曝光、点赞、评论、转发）。",
       "GET", "/analytics/posts", [
           P("from", "From", "开始日期", "Optional. Start date, such as 2026-11-01. Only the date part is used.", convert="ymd"),
           P("to", "To", "结束日期", "Optional. End date, such as 2026-11-30. Only the date part is used.", convert="ymd"),
           LIMIT(), CURSOR,
       ], response="list"),
]

BY_KEY = {op["key"]: op for op in OPERATIONS}
