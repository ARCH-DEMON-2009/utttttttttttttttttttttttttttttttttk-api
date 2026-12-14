# Utkarsh API Documentation

## Base URL
`https://your-render-service.onrender.com`

## Authentication
No traditional API key required. The API uses CSRF token mechanism for POST requests.

**Setup:**
- Set `TELEGRAM_BOT_TOKEN` as a Render secret (optional for bot functionality)
- Set `FLASK_PORT` environment variable (default: 5000)
- The API automatically loads `.env` via `python-dotenv`

---

## Home & Status Endpoints

### `GET /`
**Description:** API documentation and status  
**Response:**
```json
{
  "endpoints": {
    "/cat_type?master_id=<id>": "GET - Get parent categories",
    "/get_cat?master_id=<id>&type_id=<id>": "GET - Get child categories",
    "/get_combo_tiles?combo_course_id=<id>": "GET - Get combo tiles",
    "/get_courses?type_id=<id>&sub_type_id=<id>&text=<text>&page=<page>": "GET - Get courses",
    "/get_layer_three_content?course_id=<id>&subject_id=<id>&topic_id=<id>": "GET - Get layer three content",
    "/get_tiles?course_id=<id>": "GET - Get tiles data",
    "/get_video_meta?userid=<id>&item_id=<id>&course_id=<id>&tile_id=<id>": "GET - Get video metadata",
    "/master_cat": "GET - Get master categories",
    "/refresh": "GET - Refresh cached data",
    "/status": "GET - API status"
  },
  "message": "Utkarsh API Server",
  "status": true,
  "version": "1.0.0"
}
```

### `GET /status`
**Description:** Check API status and cached data  
**Response:**
```json
{
  "endpoints": { ... },
  "message": "Utkarsh API Server",
  "status": true,
  "version": "1.0.0"
}
```

---

## Category Endpoints

### `GET /master_cat`
**Description:** Get top-level exam categories  
**Response:**
```json
{"status": true, "data": [...master_cat_array...]}
```

### `GET /cat_type?master_id=<id>`
**Description:** Get parent categories (where parent_id=0) for a master type  
**Parameters:**
- `master_id` (required): Category type ID, e.g., `11`

**Response:**
```json
{"status": true, "data": [...filtered_categories...]}
```

### `GET /get_cat?master_id=<id>&type_id=<id>`
**Description:** Get child categories filtered by master_type and parent_id  
**Parameters:**
- `master_id` (required): Master category type ID
- `type_id` (required): Parent ID filter

**Response:**
```json
{"status": true, "data": [...child_categories...]}
```

---

## Courses Endpoints

### `GET /get_courses?type_id=<id>&sub_type_id=<id>&text=<text>&page=<page>`
**Description:** Get courses for a specific category and sub-category  
**Parameters:**
- `type_id` (required): Master type ID
- `sub_type_id` (required): Sub-type/parent ID
- `text` (optional): Course branch text filter
- `page` (optional): Page number, default: 1

**Response:**
```json
{
  "status": true,
  "courses": [...course_array...],
  "total_pages": 1,
  "page": 1
}
```
**Course fields typically include:** `course_name`, `course_id`, `subject_name`, etc.

---

## Tiles & Layer Endpoints

### `GET /get_tiles?course_id=<id>&[optional params]`
**Description:** Get tiles data for a specific course  
**Parameters:**
- `course_id` (required): Course ID
- Optional: `revert_api`, `parent_id`, `tile_id`, `layer`, `type`

### `GET /get_combo_tiles?combo_course_id=<id>&[optional params]`
**Description:** Get combo tiles data for combo courses  
**Parameters:**
- `combo_course_id` (required): Combo course ID
- Optional: `revert_api`, `parent_id`, `tile_id`, `layer`, `page`, `type`

### `GET /get_layer_two?combo_course_id=<id>&subject_id=<id>&[optional params]`
**Description:** Get layer two data (course content layers)  
**Parameters:**
- `combo_course_id` (required): Combo course ID
- `subject_id` (required): Subject ID
- Optional: `revert_api`, `parent_id`, `tile_id`, `layer`, `page`, `type`

### `GET /get_layer_two_with_topic?combo_course_id=<id>&subject_id=<id>&topic_id=<id>&[optional params]`
**Description:** Get layer two data with specific topic  
**Parameters:**
- `combo_course_id` (required): Combo course ID
- `subject_id` (required): Subject ID
- `topic_id` (required): Topic ID
- Optional: `revert_api`, `parent_id`, `tile_id`, `layer`, `page`, `type`

### `GET /get_layer_three_content?course_id=<id>&subject_id=<id>&topic_id=<id>&[optional params]`
**Description:** Get layer three content (deepest content layer)  
**Parameters:**
- `course_id` (required): Course ID
- `subject_id` (required): Subject ID
- `topic_id` (required): Topic ID
- Optional: `revert_api`, `parent_id`, `tile_id`, `layer`, `page`, `type`

**Response:**
```json
{"status": true, "content_input": {...}, "base64_encoded_input": "base64", "data": {...}}
```

---

## Video Metadata Endpoint

### `GET /get_video_meta?userid=<id>&item_id=<id>&course_id=<id>&tile_id=<id>&[optional params]`
**Description:** Get video metadata from the meta API  
**Parameters:**
- `userid` (required): User ID
- `item_id` (required): Item ID
- `course_id` (required): Course ID
- `tile_id` (required): Tile ID
- Optional: `download_click` (default: "0"), `device_id`, `device_name`, `jwt`

**Response:**
```json
{"status": true, "meta_input": {...}, "encrypted_input": "base64:", "data": {...decrypted meta data...}}
```

---

## Refresh & Utility

### `GET /refresh`
**Description:** Refresh the cached master data  
**Response:** `{"status": true, "message": "Cache refreshed"}`

---

## Frontend Integration Guide

### JavaScript Usage

```javascript
// Base fetch function with error handling
async function apiFetch(endpoint, options = {}) {
  const url = `https://your-render-service.onrender.com${endpoint}`;
  const response = await fetch(url, options);
  
  if (!response.ok) {
    throw new Error(`API error: ${response.status}`);
  }
  
  return response.json();
}

// Example: Get master categories
async function loadMasterCategories() {
  const data = await apiFetch('/master_cat');
  if (data.status) {
    return data.data;
  }
  throw new Error('Failed to fetch master categories');
}

// Example: Get courses with pagination
async function loadCourses(typeId, subTypeId, page = 1) {
  const data = await apiFetch('/get_courses', {
    method: 'GET',
    params: {
      type_id: typeId,
      sub_type_id: subTypeId,
      page: page
    }
  });
  return data;
}

// Example: Get layer three content
async function loadLayerThreeContent(courseId, subjectId, topicId) {
  const data = await apiFetch('/get_layer_three_content', {
    method: 'GET',
    params: {
      course_id: courseId,
      subject_id: subjectId,
      topic_id: topicId
    }
  });
  return data;
}
```

### HTML Example

```html
<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>Utkarsh Courses</title>
  <style>
    * { margin: 0; padding: 0; box-sizing: border-box; }
    body { font-family: Arial, sans-serif; background: #f5f5f5; min-height: 100vh; }
    .nav { background: #2c3e50; color: white; padding: 1rem; }
    .container { max-width: 1200px; margin: 2rem auto; padding: 0 1rem; }
    .card { background: white; margin-bottom: 1.5rem; border-radius: 8px; overflow: hidden; }
    .btn { padding: 0.5rem 1rem; margin: 0.2rem; cursor: pointer; }
  </style>
</head>
<body>
  <div class="nav">
    <h2>Utkarsh API Explorer</h2>
  </div>
  
  <div class="container">
    <div id="app">
      <!-- Categories will load here -->
    </div>
  </div>

  <script>
    // Initialize on load
    document.addEventListener('DOMContentLoaded', async () => {
      try {
        // Load master categories
        const masterData = await apiFetch('/master_cat');
        if (masterData.status) {
          console.log('Master categories:', masterData.data);
        }
        
        // Load courses example
        const courses = await apiFetch('/get_courses?type_id=11&sub_type_id=0&page=1');
        console.log('Courses:', courses);
      } catch (error) {
        console.error('API Error:', error);
      }
    });
  </script>
</body>
</html>