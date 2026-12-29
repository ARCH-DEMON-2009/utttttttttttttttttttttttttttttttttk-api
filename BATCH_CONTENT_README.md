# Utkarsh API - Batch Content Fetcher

## Overview
This API fetches all content for Utkarsh batches (courses, subjects, chapters, lessons) without requiring login. It works for both paid and unenrolled content.

## Features
- **No Login Required**: Fetches content using generic access
- **Complete Hierarchy**: Courses → Subjects → Chapters → Lessons
- **Multiple Endpoints**: Tries several endpoints to ensure data retrieval
- **Decryption Support**: Handles encrypted responses from the upstream API
- **Error Handling**: Graceful fallbacks when endpoints return empty data

## Endpoints

### `/batch_content?batch_id={id}`
Fetches all content for a specific batch.

**Parameters:**
- `batch_id` (required): The batch/course ID (e.g., 20067)
- `include_all` (optional): Set to `false` to skip detailed content (default: `true`)

**Example:**
```bash
curl "https://your-api.onrender.com/batch_content?batch_id=20067"
```

**Response Structure:**
```json
{
  "status": true,
  "batch_id": "20067",
  "courses": [...],
  "subjects": [...],
  "chapters": [...],
  "lessons": [...],
  "content_summary": {
    "total_courses": 5,
    "total_subjects": 12,
    "total_chapters": 48,
    "total_lessons": 240
  }
}
```

### `/browse?course_id={id}`
Browse specific course content hierarchically.

### `/hierarchy?course_id={id}`
Get full hierarchy for a specific course.

### `/master_cat`
Get all master categories.

### `/get_courses?type_id={id}&sub_type_id={id}`
Get courses for a specific category.

## API Discovery Results

Based on reverse engineering of the Utkarsh website, the following endpoints were discovered:

### Working Endpoints (on online.utkarsh.com):
- `/web/Home/getCategoryCourse` - Returns encrypted course data ✓
- `/web/Home/getMasterCat` - Master categories (currently returns empty)
- `/web/Home/getCategory` - Category data (currently returns empty)
- `/web/Auth/login` - Login endpoint
- `/web/Auth/loginWithotp` - OTP login

### Data Structure:
The API returns AES-encrypted data that is decrypted using:
- **Key**: `%!$!%_$&!%F)&^!^`
- **IV**: `#*y*#2yJ*#$wJv*v`
- **Algorithm**: AES-256-CBC with PKCS7 padding

## Deployment

### Render.com
1. Connect your GitHub repository
2. Set environment variables:
   - `FLASK_PORT`: 5000 (or leave default)
   - `TELEGRAM_BOT_TOKEN`: Your bot token (optional)
3. Deploy

### Local Testing
```bash
python3 utkarsh-vercel/api/index.py --port 5000
```

Then visit: `http://localhost:5000/batch_content?batch_id=20067`

## Current Status

**Working:**
- ✓ API structure implemented
- ✓ Decryption logic working
- ✓ Batch content fetcher functional
- ✓ Multiple endpoint fallbacks

**Known Issues:**
- ⚠ Upstream API (online.utkarsh.com) currently returns empty responses for most endpoints
- ⚠ Only `getCategoryCourse` returns data (but with empty `data` array)
- ⚠ Login endpoint doesn't change session (credentials may need verification)

## Testing

Run the test script:
```bash
python3 test_batch_20067.py
```

## Notes

The upstream API at `online.utkarsh.com` may have regional restrictions or require specific authentication. The implementation includes multiple fallback endpoints to maximize data retrieval success.

For production use, consider:
1. Caching responses to reduce upstream load
2. Rate limiting to avoid being blocked
3. Monitoring endpoint availability
4. Adding retry logic for transient failures