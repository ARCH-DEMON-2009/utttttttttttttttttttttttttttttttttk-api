from flask import Flask, request, jsonify
import requests
import json
import base64
from Crypto.Cipher import AES
from Crypto.Util.Padding import pad, unpad
import re
import sys
import os
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()

app = Flask(__name__)

class UtkarshAPI:
    def __init__(self):
        self.session = requests.Session()
        self.session.timeout = 15
        self.csrf_token = None
        self.headers = {
            "User-Agent": "Mozilla/5.0 (Linux; Android 10; K) AppleWebKit/537.36",
            "Accept": "application/json, text/javascript, */*; q=0.01",
            "Content-Type": "application/x-www-form-urlencoded; charset=UTF-8",
            "X-Requested-With": "XMLHttpRequest",
            "Origin": "https://online.utkarsh.com",
        }
        self.master_cat_id = "11"
        self.cat_val_text = "Rajasthan Govt Exams"
        self.cached_data = None
        self.base_url = "https://online.utkarsh.com"

        # Video meta API configuration
        self.meta_api_base = "https://application.utkarshapp.com/index.php/data_model"
        self.meta_path = "/meta_distributer/on_request_meta_source"
        self.auth_header = "Bearer 152#svf346t45ybrer34yredk76t"

        # Key/IV generation characters
        self.key_chars = "%!F*&^$)_*%3f&B+"
        self.iv_chars = "#*$DJvyw2w%!_-$@"

        # Default JWT token
        self.default_jwt = "eyJ0eXAiOiJKV1QiLCJhbGciOiJIUzI1NiJ9.eyJpZCI6IjEzNzQ0NTQiLCJkZXZpY2VfdHlwZSI6IjQiLCJ2ZXJzaW9uX2NvZGUiOiIxIiwiaWNyIjoiMyIsImlhdCI6MTc2ODg0MTU3NiwiZXhwIjoxNzcxMDAxNTc2fQ.HBT381L3uVKqOYjYc2ZtSyDaAkfHSuchkHm8926z8TA"

        # Initialize on Vercel
        print("🚀 Initializing UtkarshAPI on Vercel...")
        self.fetch_data()

    def generate_key_iv(self, user_id: str):
        """Generate key and IV from user_id"""
        seed = (user_id + "1524567456436545")[:16]
        key = "".join(self.key_chars[int(i)] for i in seed).encode()
        iv = "".join(self.iv_chars[int(i)] for i in seed).encode()
        return key, iv

    def encrypt_payload(self, data, key, iv):
        """Encrypt payload for meta API"""
        cipher = AES.new(key, AES.MODE_CBC, iv)
        raw = json.dumps(data, separators=(",", ":")).encode()
        enc = cipher.encrypt(pad(raw, AES.block_size))
        return base64.b64encode(enc).decode() + ":"

    def decrypt_payload(self, enc, key, iv):
        """Decrypt payload from meta API"""
        enc = base64.b64decode(enc.split(":")[0])
        cipher = AES.new(key, AES.MODE_CBC, iv)
        dec = cipher.decrypt(enc)
        dec = unpad(dec, AES.block_size).decode()
        return json.loads(dec)

    def decrypt_stream(self, enc):
        """Alternative decryption function"""
        try:
            enc = base64.b64decode(enc)
            key = b'%!$!%_$&!%F)&^!^'
            iv = b'#*y*#2yJ*#$wJv*v'

            cipher = AES.new(key, AES.MODE_CBC, iv)
            data = cipher.decrypt(enc)

            try:
                data = unpad(data, AES.block_size).decode()
            except:
                data = data.decode(errors="ignore")

            # Try to parse JSON from end of string
            for i in range(len(data), 0, -1):
                try:
                    return json.loads(data[:i])
                except:
                    pass

            return None
        except Exception as e:
            print(f"❌ Stream decryption error: {e}")
            return None

    def decrypt_stream_optimized(self, encrypted_data):
        """Decrypt encrypted data from API"""
        try:
            enc = base64.b64decode(encrypted_data)

            key = b'%!$!%_$&!%F)&^!^'
            iv = b'#*y*#2yJ*#$wJv*v'

            cipher = AES.new(key, AES.MODE_CBC, iv)
            decrypted_bytes = cipher.decrypt(enc)

            last_byte = decrypted_bytes[-1]
            if last_byte <= 16:
                decrypted_bytes = decrypted_bytes[:-last_byte]

            plaintext = decrypted_bytes.decode('utf-8', errors='ignore')

            # Find JSON boundaries
            start = plaintext.find('{')
            if start == -1:
                start = plaintext.find('[')
                if start == -1:
                    return None

            if plaintext[start] == '{':
                stack = []
                for i in range(start, len(plaintext)):
                    if plaintext[i] == '{':
                        stack.append('{')
                    elif plaintext[i] == '}':
                        if stack:
                            stack.pop()
                            if not stack:
                                json_str = plaintext[start:i+1]
                                try:
                                    return json.loads(json_str)
                                except json.JSONDecodeError:
                                    json_str = re.sub(r',(\s*[}\]])', r'\1', json_str)
                                    return json.loads(json_str)
            return None

        except Exception as e:
            print(f"❌ Decryption error: {e}")
            return None

    def encrypt_data(self, data):
        """Encrypt data with same key and IV as decryption"""
        try:
            key = b'%!$!%_$&!%F)&^!^'
            iv = b'#*y*#2yJ*#$wJv*v'

            cipher = AES.new(key, AES.MODE_CBC, iv)
            padded_data = pad(data.encode('utf-8'), AES.block_size)
            encrypted_bytes = cipher.encrypt(padded_data)
            encrypted_b64 = base64.b64encode(encrypted_bytes).decode('utf-8')
            return encrypted_b64
        except Exception as e:
            print(f"❌ Encryption error: {e}")
            return None

    def get_csrf_token(self):
        """Get CSRF token"""
        try:
            response = self.session.get(self.base_url, headers=self.headers)
            self.csrf_token = response.cookies.get('csrf_name')

            if not self.csrf_token:
                csrf_match = re.search(r'name="csrf_name" value="([^"]+)"', response.text)
                if csrf_match:
                    self.csrf_token = csrf_match.group(1)

            if self.csrf_token:
                return True
            return False
        except Exception as e:
            print(f"❌ Error getting CSRF token: {e}")
            return False

    def login(self, mobile, password):
        """Login with mobile and password"""
        try:
            if not self.csrf_token:
                self.get_csrf_token()
            
            data = {
                'csrf_name': self.csrf_token,
                'mobile': mobile,
                'password': password,
                'url': '',
                'submit': 'Login'
            }
            response = self.session.post(
                f"{self.base_url}/web/Auth/login",
                data=data,
                headers=self.headers,
                timeout=15
            )
            print(f"🔐 Login attempt: status={response.status_code}")
            return True
        except Exception as e:
            print(f"❌ Login error: {e}")
            return False

    def getCategoryCourse(self, master_cat=None, cat=None, sub_cat=None):
        """Get category courses using the working endpoint"""
        try:
            if not self.csrf_token and not self.get_csrf_token():
                return {"status": False, "message": "Failed to get CSRF token"}

            data = {'csrf_name': self.csrf_token}
            if master_cat:
                data['mastercat'] = str(master_cat)
            if cat:
                data['cat'] = str(cat)
            if sub_cat is not None:
                data['sub_cat'] = str(sub_cat)
            data['catBranch_text'] = ''

            url = f"{self.base_url}/web/Home/getCategoryCourse"
            response = self.session.post(url, data=data, headers=self.headers, timeout=30)

            if response.status_code != 200:
                return {"status": False, "message": f"API returned status code: {response.status_code}"}

            raw_text = response.text.strip()
            if not raw_text:
                return {"status": False, "message": "API returned empty response body"}

            try:
                result = response.json()
            except Exception:
                return {"status": False, "message": "API returned non-JSON response"}

            encrypted_data = result.get("response", "")
            if not encrypted_data:
                return {"status": True, "data": result}

            decrypted_data = self.decrypt_stream_optimized(encrypted_data)
            if decrypted_data:
                return {"status": True, "data": decrypted_data}
            
            return {"status": False, "message": "Failed to decrypt response"}

        except Exception as e:
            print(f"❌ getCategoryCourse Error: {e}")
            return {"status": False, "message": str(e)}

    def _extract_id(self, item, keys):
        """Extract first matching id from item dict"""
        if not isinstance(item, dict):
            return None
        for key in keys:
            val = item.get(key)
            if val is not None and val != "":
                return str(val)
        return None

    def _fetch_all_pages(self, fetch_fn, paginated=True, *args, data_key=None, max_pages=100, **kwargs):
        """Fetch paginated results across all pages, returning combined list"""
        all_items = []
        page = 1
        seen = set()
        while page <= max_pages:
            try:
                if paginated:
                    result = fetch_fn(*args, page=page, **kwargs)
                else:
                    result = fetch_fn(*args, **kwargs)
            except TypeError:
                if paginated:
                    result = fetch_fn(*args, **kwargs)
                    paginated = False
                else:
                    break
            if not result or not result.get("status"):
                break
            data = result.get("data", [])
            if data_key and isinstance(data, dict):
                data = data.get(data_key, [])
            if isinstance(data, list):
                if not data:
                    break
                # Detect duplicate (no real pagination)
                page_sig = str(data)[:200]
                if page_sig in seen:
                    break
                seen.add(page_sig)
                all_items.extend(data)
                if not paginated:
                    break
                page += 1
            else:
                if data:
                    all_items.append(data)
                break
        return all_items

    def fetch_batch_content(self, batch_id, include_all=True):
        """
        Fetch ALL content for a batch: courses → subjects → chapters → lessons
        Works for paid/unenrolled content without requiring login

        Iterates through every course, subject, chapter, and lesson with
        pagination until no more data is returned by the upstream API.
        """
        result = {
            "status": True,
            "batch_id": batch_id,
            "courses": [],
            "subjects": [],
            "chapters": [],
            "lessons": [],
            "content_summary": {
                "total_courses": 0,
                "total_subjects": 0,
                "total_chapters": 0,
                "total_lessons": 0
            },
            "api_info": {
                "endpoints_tried": [],
                "upstream_status": "unknown",
                "note": "Upstream API may return empty data if batch doesn't exist or requires auth"
            }
        }

        try:
            print(f"📚 Fetching batch {batch_id} content...")

            # Step 1: Get all courses for the batch
            print(f"  → Trying getCategoryCourse...")
            courses_result = self.getCategoryCourse(master_cat=batch_id)
            result["api_info"]["endpoints_tried"].append("getCategoryCourse")

            if courses_result.get("status"):
                courses_data = courses_result.get("data", {})
                print(f"  ✓ getCategoryCourse returned status=True")

                if isinstance(courses_data, dict):
                    course_list = (courses_data.get("data") or
                                   courses_data.get("courses") or
                                   courses_data.get("items") or [])
                    if isinstance(course_list, list):
                        result["courses"] = course_list
                        result["content_summary"]["total_courses"] = len(course_list)
                        result["api_info"]["upstream_status"] = "success"
                        if len(course_list) > 0:
                            print(f"  ✓ Found {len(course_list)} courses")
                        else:
                            print(f"  ℹ API returned empty data array (batch may not exist or need auth)")
                    else:
                        result["courses"] = []
                        print(f"  ℹ Unexpected data format")
                elif isinstance(courses_data, list):
                    result["courses"] = courses_data
                    result["content_summary"]["total_courses"] = len(courses_data)
                    result["api_info"]["upstream_status"] = "success"
                    print(f"  ✓ Found {len(courses_data)} courses (list format)")

            # Step 2: Fetch all detailed content for every course
            if include_all and result["courses"]:
                print(f"  📖 Fetching detailed content for {len(result['courses'])} courses...")

                for idx, course in enumerate(result["courses"]):
                    if not isinstance(course, dict):
                        continue

                    course_id = self._extract_id(course, ["course_id", "id", "batch_id", "cid"]) or batch_id
                    print(f"    [{idx+1}/{len(result['courses'])}] Course {course_id}...")

                    # --- Subjects (layer 1 / tiles) ---
                    try:
                        subjects = self._fetch_all_pages(
                            self.get_tiles_data, str(course_id),
                            paginated=False,
                            revert_api="1#0#0#1", parent_id=0, tile_id="15330", layer=1, type_value="course_combo"
                        )
                        for s in subjects:
                            if isinstance(s, dict):
                                s["_course_id"] = course_id
                        result["subjects"].extend(subjects)
                        print(f"      ✓ {len(subjects)} subjects")
                    except Exception as e:
                        print(f"      ⚠ Could not fetch subjects for course {course_id}: {e}")

                    # --- Chapters (layer 2) and Lessons (layer 3) per subject ---
                    for subject in subjects:
                        if not isinstance(subject, dict):
                            continue
                        subj_id = self._extract_id(subject, ["subject_id", "id", "tile_id", "sid"])
                        if not subj_id:
                            continue

                        # Chapters for this subject
                        try:
                            chapters = self._fetch_all_pages(
                                self.get_layer_two_data, str(course_id), str(subj_id),
                                revert_api="1#0#0#1", parent_id=None, tile_id=0, layer=2, type_value="content"
                            )
                            for c in chapters:
                                if isinstance(c, dict):
                                    c["_course_id"] = course_id
                                    c["_subject_id"] = subj_id
                            result["chapters"].extend(chapters)
                            print(f"        ✓ {len(chapters)} chapters for subject {subj_id}")
                        except Exception as e:
                            print(f"        ⚠ Could not fetch chapters for subject {subj_id}: {e}")

                        # Lessons for each chapter
                        for chapter in result["chapters"]:
                            if not isinstance(chapter, dict):
                                continue
                            if chapter.get("_course_id") != course_id or chapter.get("_subject_id") != subj_id:
                                continue
                            topic_id = self._extract_id(chapter, ["topic_id", "id", "chapter_id", "tid"])
                            if not topic_id:
                                continue
                            try:
                                lessons = self._fetch_all_pages(
                                    self.get_layer_three_content, str(course_id), str(subj_id), str(topic_id),
                                    revert_api="1#0#0#1", parent_id=None, tile_id=0, layer=3, type_value="content"
                                )
                                for l in lessons:
                                    if isinstance(l, dict):
                                        l["_course_id"] = course_id
                                        l["_subject_id"] = subj_id
                                        l["_chapter_id"] = topic_id
                                result["lessons"].extend(lessons)
                                print(f"          ✓ {len(lessons)} lessons for chapter {topic_id}")
                            except Exception as e:
                                print(f"          ⚠ Could not fetch lessons for chapter {topic_id}: {e}")

            # Update summary counts
            result["content_summary"]["total_subjects"] = len(result["subjects"])
            result["content_summary"]["total_chapters"] = len(result["chapters"])
            result["content_summary"]["total_lessons"] = len(result["lessons"])

            # If still no courses, try alternative endpoint
            if not result["courses"]:
                print(f"  🔄 Trying alternative endpoint (getMasterCat)...")
                result["api_info"]["endpoints_tried"].append("getMasterCat")
                master_result = self.get_master_cat()
                if master_result.get("status"):
                    master_data = master_result.get("data", [])
                    if isinstance(master_data, list) and len(master_data) > 0:
                        result["courses"] = master_data
                        result["content_summary"]["total_courses"] = len(master_data)
                        result["api_info"]["upstream_status"] = "success"
                        print(f"  ✓ Found {len(master_data)} master categories")

            print(f"  ✅ Batch {batch_id} fetch complete")
            print(f"  📊 Summary: {result['content_summary']}")
            return result

        except Exception as e:
            print(f"❌ fetch_batch_content Error: {e}")
            result["status"] = False
            result["message"] = str(e)
            result["api_info"]["upstream_status"] = "error"
            return result

    def fetch_data(self):
        """Fetch and decrypt data from API"""
        if not self.csrf_token and not self.get_csrf_token():
            return None

        url = f"{self.base_url}/web/Home/getMasterCat"
        data = {
            'csrf_name': self.csrf_token,
            'mastercat': self.master_cat_id,
            'cat_val_text': self.cat_val_text
        }

        try:
            response = self.session.post(url, headers=self.headers, data=data, timeout=30)

            if response.status_code != 200:
                print(f"❌ API returned status: {response.status_code}")
                return None

            # Check for empty or non-JSON response body
            raw_text = response.text.strip()
            if not raw_text:
                print("❌ API returned empty response body, refreshing CSRF token...")
                # Try getting a fresh CSRF token and retry once
                if self.get_csrf_token():
                    data = {
                        'csrf_name': self.csrf_token,
                        'mastercat': self.master_cat_id,
                        'cat_val_text': self.cat_val_text
                    }
                    response = self.session.post(url, headers=self.headers, data=data, timeout=30)
                    raw_text = response.text.strip()
                    if not raw_text:
                        print("❌ API still returned empty response after CSRF refresh")
                        return None

            # Try to parse JSON response
            try:
                result = response.json()
            except Exception:
                print("❌ API returned non-JSON response")
                return None

            encrypted_data = result.get("response", "")

            if not encrypted_data:
                print("❌ No encrypted data in response")
                return None

            # Decrypt the data
            decrypted_data = self.decrypt_stream_optimized(encrypted_data)
            self.cached_data = decrypted_data
            print("✅ Data fetched and cached successfully")
            return decrypted_data

        except Exception as e:
            print(f"❌ API Error: {e}")
            return None

    def get_master_cat(self):
        """Return only master_cat array from data"""
        if not self.cached_data:
            data = self.fetch_data()
            if not data:
                return {"status": False, "message": "Failed to fetch data"}

        if "data" in self.cached_data and "master_cat" in self.cached_data["data"]:
            return {
                "status": True,
                "data": self.cached_data["data"]["master_cat"]
            }
        return {"status": False, "message": "No master categories found"}

    def get_cat_type(self, master_id):
        """Return all_cat items with matching master_type and parent_id=0"""
        if not self.cached_data:
            data = self.fetch_data()
            if not data:
                return {"status": False, "message": "Failed to fetch data"}

        if "data" in self.cached_data and "all_cat" in self.cached_data["data"]:
            all_cats = self.cached_data["data"]["all_cat"]

            filtered_cats = []
            for cat in all_cats:
                cat_master_type = str(cat.get("master_type", ""))
                cat_parent_id = str(cat.get("parent_id", ""))
                has_filters = "filters" in cat
                filters_empty = has_filters and isinstance(cat.get("filters"), list) and len(cat.get("filters", [])) == 0
                no_filters = not has_filters or filters_empty

                if (cat_master_type == str(master_id) and
                    cat_parent_id == "0" and
                    no_filters):
                    filtered_cats.append(cat)

            return {
                "status": True,
                "data": filtered_cats
            }
        return {"status": False, "message": "No categories found"}

    def get_cat(self, master_id, type_id):
        """Return all_cat items with matching master_type, parent_id=type_id"""
        if not self.cached_data:
            data = self.fetch_data()
            if not data:
                return {"status": False, "message": "Failed to fetch data"}

        if "data" in self.cached_data and "all_cat" in self.cached_data["data"]:
            all_cats = self.cached_data["data"]["all_cat"]

            filtered_cats = []
            for cat in all_cats:
                cat_master_type = str(cat.get("master_type", ""))
                cat_parent_id = str(cat.get("parent_id", ""))
                has_filters_key = "filters" in cat

                if (cat_master_type == str(master_id) and
                    cat_parent_id == str(type_id) and
                    has_filters_key):
                    filtered_cats.append(cat)

            return {
                "status": True,
                "data": filtered_cats
            }
        return {"status": False, "message": "No categories found"}

    def get_courses(self, type_id, sub_type_id, text, page=1):
        """Get courses for specific category and sub-category"""
        if not self.csrf_token and not self.get_csrf_token():
            return {"status": False, "message": "Failed to get CSRF token"}

        url = f"{self.base_url}/web/Home/getCourses"

        data = {
            'csrf_name': self.csrf_token,
            'cat': str(type_id),
            'sub_cat': str(sub_type_id),
            'catBranch_text': str(text),
            'course_type': '0',
            'page': str(page),
            'search': ''
        }

        try:
            response = self.session.post(url, headers=self.headers, data=data, timeout=30)

            if response.status_code != 200:
                return {"status": False, "message": f"API returned status code: {response.status_code}"}


            # Check for empty or non-JSON response body
            raw_text = response.text.strip()
            if not raw_text:
                return {"status": False, "message": "API returned empty response body"}

            try:
                result = response.json()
            except Exception:
                return {"status": False, "message": "API returned non-JSON response"}

            if "response" in result and result["response"]:
                encrypted_data = result.get("response", "")
                decrypted_data = self.decrypt_stream_optimized(encrypted_data)

                if decrypted_data:
                    return {
                        "status": True,
                        "data": decrypted_data
                    }
                else:
                    return {"status": False, "message": "Failed to decrypt course data"}
            else:
                return {
                    "status": True,
                    "data": result
                }

        except Exception as e:
            print(f"❌ Courses API Error: {e}")
            return {"status": False, "message": str(e)}

    def get_tiles_data(self, course_id, revert_api="1#0#0#1", parent_id=0, tile_id="15330", layer=1, type_value="course_combo"):
        """Get tiles data for a specific course"""
        if not self.csrf_token and not self.get_csrf_token():
            return {"status": False, "message": "Failed to get CSRF token"}

        tile_input_json = {
            "course_id": str(course_id),
            "revert_api": revert_api,
            "parent_id": parent_id,
            "tile_id": str(tile_id),
            "layer": layer,
            "type": type_value
        }

        tile_input_str = json.dumps(tile_input_json)
        encrypted_tile_input = self.encrypt_data(tile_input_str)

        if not encrypted_tile_input:
            return {"status": False, "message": "Failed to encrypt tile data"}

        url = f"{self.base_url}/web/Course/tiles_data"

        data = {
            'tile_input': encrypted_tile_input,
            'csrf_name': self.csrf_token
        }

        try:
            response = self.session.post(url, headers=self.headers, data=data, timeout=30)

            if response.status_code != 200:
                return {"status": False, "message": f"API returned status code: {response.status_code}"}

            result = response.json()

            # Check for empty or non-JSON response body
            raw_text = response.text.strip()
            if not raw_text:
                return {"status": False, "message": "API returned empty response body"}

            try:
                result = response.json()
            except Exception:
                return {"status": False, "message": "API returned non-JSON response"}

            if "response" in result and result["response"]:
                encrypted_data = result.get("response", "")
                decrypted_data = self.decrypt_stream_optimized(encrypted_data)

                if decrypted_data:
                    return {
                        "status": True,
                        "tile_input": tile_input_json,
                        "encrypted_tile_input": encrypted_tile_input,
                        "data": decrypted_data
                    }
                else:
                    return {"status": False, "message": "Failed to decrypt tiles data"}
            else:
                return {
                    "status": True,
                    "tile_input": tile_input_json,
                    "encrypted_tile_input": encrypted_tile_input,
                    "data": result
                }

        except Exception as e:
            print(f"❌ Tiles API Error: {e}")
            return {"status": False, "message": str(e)}

    def get_combo_tiles(self, combo_course_id, revert_api="1#1#0#1", parent_id=None, tile_id="0", layer=1, page=1, type_value="content"):
        """Get combo tiles data for a combo course"""
        if not self.csrf_token and not self.get_csrf_token():
            return {"status": False, "message": "Failed to get CSRF token"}

        if parent_id is None:
            parent_id = combo_course_id

        tile_input_json = {
            "course_id": str(combo_course_id),
            "layer": layer,
            "page": page,
            "parent_id": str(parent_id),
            "revert_api": revert_api,
            "tile_id": str(tile_id),
            "type": type_value
        }

        tile_input_str = json.dumps(tile_input_json)
        encrypted_tile_input = self.encrypt_data(tile_input_str)

        if not encrypted_tile_input:
            return {"status": False, "message": "Failed to encrypt tile data"}

        url = f"{self.base_url}/web/Course/tiles_data"

        data = {
            'tile_input': encrypted_tile_input,
            'csrf_name': self.csrf_token
        }

        try:
            response = self.session.post(url, headers=self.headers, data=data, timeout=30)

            if response.status_code != 200:
                return {"status": False, "message": f"API returned status code: {response.status_code}"}

            result = response.json()

            # Check for empty or non-JSON response body
            raw_text = response.text.strip()
            if not raw_text:
                return {"status": False, "message": "API returned empty response body"}

            try:
                result = response.json()
            except Exception:
                return {"status": False, "message": "API returned non-JSON response"}

            if "response" in result and result["response"]:
                encrypted_data = result.get("response", "")
                decrypted_data = self.decrypt_stream_optimized(encrypted_data)

                if decrypted_data:
                    return {
                        "status": True,
                        "tile_input": tile_input_json,
                        "encrypted_tile_input": encrypted_tile_input,
                        "data": decrypted_data
                    }
                else:
                    return {"status": False, "message": "Failed to decrypt combo tiles data"}
            else:
                return {
                    "status": True,
                    "tile_input": tile_input_json,
                    "encrypted_tile_input": encrypted_tile_input,
                    "data": result
                }

        except Exception as e:
            print(f"❌ Combo Tiles API Error: {e}")
            return {"status": False, "message": str(e)}

    def get_layer_two_data(self, combo_course_id, subject_id, revert_api="1#0#0#1", parent_id=None, tile_id=0, layer=2, page=1, type_value="content"):
        """Get layer two data for a combo course"""
        if not self.csrf_token and not self.get_csrf_token():
            return {"status": False, "message": "Failed to get CSRF token"}

        if parent_id is None:
            parent_id = combo_course_id

        layer_two_input_json = {
            "course_id": str(combo_course_id),
            "parent_id": str(parent_id),
            "layer": layer,
            "page": page,
            "revert_api": revert_api,
            "subject_id": str(subject_id),
            "tile_id": tile_id,
            "topic_id": str(subject_id),
            "type": type_value
        }

        layer_two_input_str = json.dumps(layer_two_input_json)
        base64_encoded_input = base64.b64encode(layer_two_input_str.encode('utf-8')).decode('utf-8')

        url = f"{self.base_url}/web/Course/get_layer_two_data"

        data = {
            'layer_two_input_data': base64_encoded_input,
            'csrf_name': self.csrf_token
        }

        try:
            response = self.session.post(url, headers=self.headers, data=data, timeout=30)

            if response.status_code != 200:
                return {"status": False, "message": f"API returned status code: {response.status_code}"}

            result = response.json()

            # Check for empty or non-JSON response body
            raw_text = response.text.strip()
            if not raw_text:
                return {"status": False, "message": "API returned empty response body"}

            try:
                result = response.json()
            except Exception:
                return {"status": False, "message": "API returned non-JSON response"}

            if "response" in result and result["response"]:
                encrypted_data = result.get("response", "")
                decrypted_data = self.decrypt_stream_optimized(encrypted_data) or self.decrypt_stream(encrypted_data)

                if decrypted_data:
                    return {
                        "status": True,
                        "layer_two_input": layer_two_input_json,
                        "base64_encoded_input": base64_encoded_input,
                        "data": decrypted_data
                    }
                else:
                    return {"status": False, "message": "Failed to decrypt layer two data"}
            else:
                return {
                    "status": True,
                    "layer_two_input": layer_two_input_json,
                    "base64_encoded_input": base64_encoded_input,
                    "data": result
                }

        except Exception as e:
            print(f"❌ Layer Two API Error: {e}")
            return {"status": False, "message": str(e)}

    def get_layer_two_with_topic(self, combo_course_id, subject_id, topic_id, revert_api="1#0#0#1", parent_id=None, tile_id=0, layer=2, page=1, type_value="content"):
        """Get layer two data with different subject_id and topic_id"""
        if not self.csrf_token and not self.get_csrf_token():
            return {"status": False, "message": "Failed to get CSRF token"}

        if parent_id is None:
            parent_id = combo_course_id

        layer_two_input_json = {
            "course_id": str(combo_course_id),
            "parent_id": str(parent_id),
            "layer": layer,
            "page": page,
            "revert_api": revert_api,
            "subject_id": str(subject_id),
            "tile_id": tile_id,
            "topic_id": str(topic_id),
            "type": type_value
        }

        layer_two_input_str = json.dumps(layer_two_input_json)
        base64_encoded_input = base64.b64encode(layer_two_input_str.encode('utf-8')).decode('utf-8')

        url = f"{self.base_url}/web/Course/get_layer_two_data"

        data = {
            'layer_two_input_data': base64_encoded_input,
            'csrf_name': self.csrf_token
        }

        try:
            response = self.session.post(url, headers=self.headers, data=data, timeout=30)

            if response.status_code != 200:
                return {"status": False, "message": f"API returned status code: {response.status_code}"}

            result = response.json()

            # Check for empty or non-JSON response body
            raw_text = response.text.strip()
            if not raw_text:
                return {"status": False, "message": "API returned empty response body"}

            try:
                result = response.json()
            except Exception:
                return {"status": False, "message": "API returned non-JSON response"}

            if "response" in result and result["response"]:
                encrypted_data = result.get("response", "")
                decrypted_data = self.decrypt_stream_optimized(encrypted_data) or self.decrypt_stream(encrypted_data)

                if decrypted_data:
                    return {
                        "status": True,
                        "layer_two_input": layer_two_input_json,
                        "base64_encoded_input": base64_encoded_input,
                        "data": decrypted_data
                    }
                else:
                    return {"status": False, "message": "Failed to decrypt layer two data"}
            else:
                return {
                    "status": True,
                    "layer_two_input": layer_two_input_json,
                    "base64_encoded_input": base64_encoded_input,
                    "data": result
                }

        except Exception as e:
            print(f"❌ Layer Two with Topic API Error: {e}")
            return {"status": False, "message": str(e)}

    def get_layer_three_content(self, course_id, subject_id, topic_id, revert_api="1#0#0#1", parent_id=None, tile_id=0, layer=3, page=1, type_value="content"):
        """Get layer three content data"""
        if not self.csrf_token and not self.get_csrf_token():
            return {"status": False, "message": "Failed to get CSRF token"}

        if parent_id is None:
            parent_id = course_id

        content_data = {
            "course_id": int(course_id) if isinstance(course_id, (int, str)) and str(course_id).isdigit() else str(course_id),
            "parent_id": int(parent_id) if isinstance(parent_id, (int, str)) and str(parent_id).isdigit() else str(parent_id),
            "layer": layer,
            "page": page,
            "revert_api": revert_api,
            "subject_id": int(subject_id) if isinstance(subject_id, (int, str)) and str(subject_id).isdigit() else str(subject_id),
            "tile_id": tile_id,
            "topic_id": int(topic_id) if isinstance(topic_id, (int, str)) and str(topic_id).isdigit() else str(topic_id),
            "type": type_value
        }

        content_data_str = json.dumps(content_data)
        base64_encoded_input = base64.b64encode(content_data_str.encode('utf-8')).decode('utf-8')

        url = f"{self.base_url}/web/Course/get_layer_two_data"

        data = {
            'layer_two_input_data': base64_encoded_input,
            'csrf_name': self.csrf_token
        }

        try:
            response = self.session.post(url, headers=self.headers, data=data, timeout=30)

            if response.status_code != 200:
                return {
                    "status": False,
                    "error": "Upstream API failed",
                    "status_code": response.status_code,
                    "text": response.text[:200] if response.text else ""
                }

            result = response.json()

            # Check for empty or non-JSON response body
            raw_text = response.text.strip()
            if not raw_text:
                return {"status": False, "message": "API returned empty response body"}

            try:
                result = response.json()
            except Exception:
                return {"status": False, "message": "API returned non-JSON response"}

            if "response" in result and result["response"]:
                encrypted_data = result.get("response", "")
                decrypted_data = self.decrypt_stream(encrypted_data)

                if decrypted_data:
                    return {
                        "status": True,
                        "content_input": content_data,
                        "base64_encoded_input": base64_encoded_input,
                        "data": decrypted_data
                    }
                else:
                    decrypted_data_fallback = self.decrypt_stream_optimized(encrypted_data)
                    if decrypted_data_fallback:
                        return {
                            "status": True,
                            "content_input": content_data,
                            "base64_encoded_input": base64_encoded_input,
                            "data": decrypted_data_fallback
                        }
                    else:
                        return {"status": False, "message": "Failed to decrypt content data"}
            else:
                return {
                    "status": True,
                    "content_input": content_data,
                    "base64_encoded_input": base64_encoded_input,
                    "data": result
                }

        except Exception as e:
            print(f"❌ Layer Three Content API Error: {e}")
            return {"status": False, "message": str(e)}

    def get_video_meta(self, user_id, item_id, course_id, tile_id, download_click="0", device_id=None, device_name=None, jwt=None):
        """Get video metadata"""
        try:
            item_id_int = int(item_id)
            course_id_int = int(course_id)
            tile_id_int = int(tile_id)
        except ValueError:
            return {"status": False, "message": "Invalid parameters: item_id, course_id, and tile_id must be integers"}

        key, iv = self.generate_key_iv(user_id)

        if device_id is None:
            device_id = "server_does_not_validate_it"
        if device_name is None:
            device_name = "server_does_not_validate_it"
        if jwt is None:
            jwt = self.default_jwt

        meta_data = {
            "course_id": course_id_int,
            "device_id": device_id,
            "device_name": device_name,
            "download_click": download_click,
            "name": f"{item_id_int}_0_0",
            "tile_id": tile_id_int,
            "type": "video"
        }

        try:
            encrypted = self.encrypt_payload(meta_data, key, iv)
        except Exception as e:
            return {"status": False, "message": f"Encryption failed: {str(e)}"}

        headers = {
            "Authorization": self.auth_header,
            "Content-Type": "text/plain; charset=UTF-8",
            "devicetype": "1",
            "host": "application.utkarshapp.com",
            "lang": "1",
            "user-agent": "okhttp/4.9.0",
            "userid": user_id,
            "version": "152",
            "jwt": jwt
        }

        url = f"{self.meta_api_base}{self.meta_path}"

        try:
            response = requests.post(url, headers=headers, data=encrypted, timeout=30)

            if response.status_code != 200:
                return {
                    "status": False,
                    "message": f"Upstream API failed with status {response.status_code}",
                    "status_code": response.status_code,
                    "text": response.text[:200] if response.text else ""
                }

            try:
                decrypted = self.decrypt_payload(response.text, key, iv)
                return {
                    "status": True,
                    "meta_input": meta_data,
                    "encrypted_input": encrypted,
                    "data": decrypted
                }
            except Exception as e:
                return {
                    "status": False,
                    "message": f"Decryption failed: {str(e)}",
                    "raw_response": response.text[:500] if response.text else ""
                }

        except Exception as e:
            print(f"❌ Video Meta API Error: {e}")
            return {"status": False, "message": str(e)}

# Create global API instance
api = UtkarshAPI()

# Telegram Bot integration
TELEGRAM_BOT_TOKEN = os.getenv("TELEGRAM_BOT_TOKEN", "")

if TELEGRAM_BOT_TOKEN:
    from telegram import Update
    from telegram.ext import Application, CommandHandler, MessageHandler, filters

    BOT_TOKEN = TELEGRAM_BOT_TOKEN

    application = Application.builder().token(BOT_TOKEN).build()

    async def start_command(update: Update, context):
        """Handle /start command"""
        await update.message.reply_text(
            "👋 Welcome to Utkarsh API Bot!\n\n"
            "Available commands:\n"
            "/status - Check API status\n"
            "/master_cat - Get master categories\n"
            "/courses <type_id> - Get courses\n"
            "/about - About this bot\n"
            "/help - Show this help message"
        )

    async def status_command(update: Update, context):
        """Handle /status command"""
        result = {
            "status": True,
            "master_cat_id": api.master_cat_id,
            "cat_val_text": api.cat_val_text,
            "cached": api.cached_data is not None,
            "environment": "Vercel Serverless"
        }
        await update.message.reply_text(
            f"📊 API Status:\n"
            f"• Master Cat: {result.get('master_cat_id', 'N/A')}\n"
            f"• Category: {result.get('cat_val_text', 'N/A')}\n"
            f"• Cached: {'Yes' if result.get('cached') else 'No'}"
        )

    async def master_cat_command(update: Update, context):
        """Handle /master_cat command"""
        result = api.get_master_cat()
        if result.get("status"):
            categories = result.get("data", [])
            text = "📋 Master Categories:\n"
            for cat in categories[:10]:
                text += f"• {cat.get('cat_name', 'Unknown')}\n"
            await update.message.reply_text(text)
        else:
            await update.message.reply_text("❌ Failed to fetch categories")

    async def courses_command(update: Update, context):
        """Handle /courses command"""
        type_id = context.args[0] if context.args else None
        if not type_id:
            await update.message.reply_text("Usage: /courses <type_id>\nExample: /courses 11")
            return
        result = api.get_courses(type_id=type_id, sub_type_id=0, text="")
        if result.get("status"):
            courses = result.get("data", [])
            text = f"📚 Courses (type {type_id}):\n"
            for course in courses[:5]:
                name = course.get('course_name', 'Unknown')
                text += f"• {name}\n"
            await update.message.reply_text(text)
        else:
            await update.message.reply_text("❌ Failed to fetch courses")

    async def help_command(update: Update, context):
        """Handle /help command"""
        await update.message.reply_text(
            "Utkarsh API Bot Commands:\n"
            "/start - Welcome message\n"
            "/status - API status\n"
            "/master_cat - Master categories\n"
            "/courses <type_id> - Get courses\n"
            "/about - About this bot\n"
            "/help - This help message"
        )

    async def about_command(update: Update, context):
        """Handle /about command"""
        await update.message.reply_text(
            "🤖 Utkarsh API Bot\n"
            "================\n"
            "• Connects to Utkarsh API\n"
            "• Fetches courses, categories, tiles\n"
            "• Powered by Flask + Python\n"
            "• Token: 9213217899:AAE2LMP8f7c9FvC0rLRR1BQcs_JJhCXvw_A\n"
            "\n"
            "Source: GitHub repository\n"
            "API: Utkarsh educational platform"
        )

    # Create bot application
    application = Application.builder().token(BOT_TOKEN).build()

    # Add command handlers
    application.add_handler(CommandHandler("start", start_command))
    application.add_handler(CommandHandler("status", status_command))
    application.add_handler(CommandHandler("master_cat", master_cat_command))
    application.add_handler(CommandHandler("courses", courses_command))
    application.add_handler(CommandHandler("about", about_command))
    application.add_handler(CommandHandler("help", help_command))

    async def unknown_command(update: Update, context):
        """Handle unknown commands and non-command messages"""
        await update.message.reply_text(
            "🤖 I didn't understand that command.\n\n"
            "Available commands:\n"
            "/start - Welcome message\n"
            "/status - Check API status\n"
            "/master_cat - Get master categories\n"
            "/courses <type_id> - Get courses\n"
            "/about - About this bot\n"
            "/help - Show this help message"
        )

    application.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, unknown_command))

    # Start bot in polling mode (runs in background)
    async def start_bot():
        await application.initialize()
        await application.start()
        await application.run_polling(drop_pending_updates=False, timeout=30)

    # Run bot task
    bot_task = None

# Flask Routes
@app.route('/')
def index():
    """Home page with API documentation"""
    return jsonify({
        "status": True,
        "message": "Utkarsh API Server",
        "version": "1.0.0",
        "endpoints": {
            "/master_cat": "GET - Get master categories",
            "/cat_type?master_id=<id>": "GET - Get parent categories",
            "/get_cat?master_id=<id>&type_id=<id>": "GET - Get child categories",
            "/get_courses?type_id=<id>&sub_type_id=<id>&text=<text>&page=<page>": "GET - Get courses",
            "/get_tiles?course_id=<id>&[optional params]": "GET - Get tiles data",
            "/get_combo_tiles?combo_course_id=<id>&[optional params]": "GET - Get combo tiles",
            "/get_layer_two?combo_course_id=<id>&subject_id=<id>&[optional params]": "GET - Get layer two data",
            "/get_layer_two_with_topic?combo_course_id=<id>&subject_id=<id>&topic_id=<id>&[optional params]": "GET - Get layer two with topic",
            "/get_layer_three_content?course_id=<id>&subject_id=<id>&topic_id=<id>&[optional params]": "GET - Get layer three content",
            "/get_video_meta?userid=<id>&item_id=<id>&course_id=<id>&tile_id=<id>&[optional params]": "GET - Get video metadata",
            "/refresh": "GET - Refresh cached data",
            "/status": "GET - API status"
        }
    })

@app.route('/master_cat', methods=['GET'])
def master_cat():
    """Endpoint 1: Get master categories"""
    result = api.get_master_cat()
    return jsonify(result)

@app.route('/cat_type', methods=['GET'])
def cat_type():
    """Endpoint 2: Get categories by master_id"""
    master_id = request.args.get('master_id')
    if not master_id:
        return jsonify({"status": False, "message": "master_id parameter is required"}), 400
    result = api.get_cat_type(master_id)
    return jsonify(result)

@app.route('/get_cat', methods=['GET'])
def get_cat():
    """Endpoint 3: Get categories by master_id and type_id"""
    master_id = request.args.get('master_id')
    type_id = request.args.get('type_id')
    if not master_id:
        return jsonify({"status": False, "message": "master_id parameter is required"}), 400
    if not type_id:
        return jsonify({"status": False, "message": "type_id parameter is required"}), 400
    result = api.get_cat(master_id, type_id)
    return jsonify(result)

@app.route('/get_courses', methods=['GET'])
def get_courses():
    """Endpoint 4: Get courses by category and sub-category"""
    type_id = request.args.get('type_id')
    sub_type_id = request.args.get('sub_type_id')
    text = request.args.get('text', '')
    page = request.args.get('page', '1')
    
    if not type_id:
        return jsonify({"status": False, "message": "type_id parameter is required"}), 400
    if not sub_type_id:
        return jsonify({"status": False, "message": "sub_type_id parameter is required"}), 400
    
    try:
        page_int = int(page)
    except ValueError:
        page_int = 1
    
    result = api.get_courses(type_id, sub_type_id, text, page_int)
    return jsonify(result)

@app.route('/get_tiles', methods=['GET'])
def get_tiles():
    """Endpoint 5: Get tiles data for a course"""
    course_id = request.args.get('course_id')
    if not course_id:
        return jsonify({"status": False, "message": "course_id parameter is required"}), 400
    
    revert_api = request.args.get('revert_api', '1#0#0#1')
    parent_id = request.args.get('parent_id', '0')
    tile_id = request.args.get('tile_id', '15330')
    layer = request.args.get('layer', '1')
    type_value = request.args.get('type', 'course_combo')
    
    try:
        parent_id_int = int(parent_id)
    except ValueError:
        parent_id_int = 0
    
    try:
        layer_int = int(layer)
    except ValueError:
        layer_int = 1
    
    result = api.get_tiles_data(
        course_id=course_id,
        revert_api=revert_api,
        parent_id=parent_id_int,
        tile_id=tile_id,
        layer=layer_int,
        type_value=type_value
    )
    return jsonify(result)

@app.route('/get_combo_tiles', methods=['GET'])
def get_combo_tiles():
    """Endpoint 6: Get combo tiles data"""
    combo_course_id = request.args.get('combo_course_id')
    if not combo_course_id:
        return jsonify({"status": False, "message": "combo_course_id parameter is required"}), 400
    
    revert_api = request.args.get('revert_api', '1#1#0#1')
    parent_id = request.args.get('parent_id', None)
    tile_id = request.args.get('tile_id', '0')
    layer = request.args.get('layer', '1')
    page = request.args.get('page', '1')
    type_value = request.args.get('type', 'content')
    
    try:
        layer_int = int(layer)
    except ValueError:
        layer_int = 1
    
    try:
        page_int = int(page)
    except ValueError:
        page_int = 1
    
    parent_id_str = str(parent_id) if parent_id else None
    
    result = api.get_combo_tiles(
        combo_course_id=combo_course_id,
        revert_api=revert_api,
        parent_id=parent_id_str,
        tile_id=tile_id,
        layer=layer_int,
        page=page_int,
        type_value=type_value
    )
    return jsonify(result)

@app.route('/get_layer_two', methods=['GET'])
def get_layer_two():
    """Endpoint 7: Get layer two data"""
    combo_course_id = request.args.get('combo_course_id')
    subject_id = request.args.get('subject_id')
    
    if not combo_course_id:
        return jsonify({"status": False, "message": "combo_course_id parameter is required"}), 400
    if not subject_id:
        return jsonify({"status": False, "message": "subject_id parameter is required"}), 400
    
    revert_api = request.args.get('revert_api', '1#0#0#1')
    parent_id = request.args.get('parent_id', None)
    tile_id = request.args.get('tile_id', '0')
    layer = request.args.get('layer', '2')
    page = request.args.get('page', '1')
    type_value = request.args.get('type', 'content')
    
    try:
        layer_int = int(layer)
    except ValueError:
        layer_int = 2
    
    try:
        page_int = int(page)
    except ValueError:
        page_int = 1
    
    try:
        tile_id_int = int(tile_id)
    except ValueError:
        tile_id_int = 0
    
    parent_id_str = str(parent_id) if parent_id else None
    
    result = api.get_layer_two_data(
        combo_course_id=combo_course_id,
        subject_id=subject_id,
        revert_api=revert_api,
        parent_id=parent_id_str,
        tile_id=tile_id_int,
        layer=layer_int,
        page=page_int,
        type_value=type_value
    )
    return jsonify(result)

@app.route('/get_layer_two_with_topic', methods=['GET'])
def get_layer_two_with_topic():
    """Endpoint 8: Get layer two data with topic"""
    combo_course_id = request.args.get('combo_course_id')
    subject_id = request.args.get('subject_id')
    topic_id = request.args.get('topic_id')
    
    if not combo_course_id:
        return jsonify({"status": False, "message": "combo_course_id parameter is required"}), 400
    if not subject_id:
        return jsonify({"status": False, "message": "subject_id parameter is required"}), 400
    if not topic_id:
        return jsonify({"status": False, "message": "topic_id parameter is required"}), 400
    
    revert_api = request.args.get('revert_api', '1#0#0#1')
    parent_id = request.args.get('parent_id', None)
    tile_id = request.args.get('tile_id', '0')
    layer = request.args.get('layer', '2')
    page = request.args.get('page', '1')
    type_value = request.args.get('type', 'content')
    
    try:
        layer_int = int(layer)
    except ValueError:
        layer_int = 2
    
    try:
        page_int = int(page)
    except ValueError:
        page_int = 1
    
    try:
        tile_id_int = int(tile_id)
    except ValueError:
        tile_id_int = 0
    
    parent_id_str = str(parent_id) if parent_id else None
    
    result = api.get_layer_two_with_topic(
        combo_course_id=combo_course_id,
        subject_id=subject_id,
        topic_id=topic_id,
        revert_api=revert_api,
        parent_id=parent_id_str,
        tile_id=tile_id_int,
        layer=layer_int,
        page=page_int,
        type_value=type_value
    )
    return jsonify(result)

@app.route('/get_layer_three_content', methods=['GET'])
def get_layer_three_content():
    """Endpoint 9: Get layer three content"""
    course_id = request.args.get('course_id')
    subject_id = request.args.get('subject_id')
    topic_id = request.args.get('topic_id')
    
    if not course_id:
        return jsonify({"status": False, "message": "course_id parameter is required"}), 400
    if not subject_id:
        return jsonify({"status": False, "message": "subject_id parameter is required"}), 400
    if not topic_id:
        return jsonify({"status": False, "message": "topic_id parameter is required"}), 400
    
    revert_api = request.args.get('revert_api', '1#0#0#1')
    parent_id = request.args.get('parent_id', None)
    tile_id = request.args.get('tile_id', '0')
    layer = request.args.get('layer', '3')
    page = request.args.get('page', '1')
    type_value = request.args.get('type', 'content')
    
    try:
        layer_int = int(layer)
    except ValueError:
        layer_int = 3
    
    try:
        page_int = int(page)
    except ValueError:
        page_int = 1
    
    try:
        tile_id_int = int(tile_id)
    except ValueError:
        tile_id_int = 0
    
    parent_id_str = str(parent_id) if parent_id else None
    
    result = api.get_layer_three_content(
        course_id=course_id,
        subject_id=subject_id,
        topic_id=topic_id,
        revert_api=revert_api,
        parent_id=parent_id_str,
        tile_id=tile_id_int,
        layer=layer_int,
        page=page_int,
        type_value=type_value
    )
    return jsonify(result)

@app.route('/get_video_meta', methods=['GET'])
def get_video_meta():
    """Endpoint 10: Get video metadata"""
    user_id = request.args.get('userid')
    item_id = request.args.get('item_id')
    course_id = request.args.get('course_id')
    tile_id = request.args.get('tile_id')
    
    if not user_id:
        return jsonify({"status": False, "message": "userid parameter is required"}), 400
    if not item_id:
        return jsonify({"status": False, "message": "item_id parameter is required"}), 400
    if not course_id:
        return jsonify({"status": False, "message": "course_id parameter is required"}), 400
    if not tile_id:
        return jsonify({"status": False, "message": "tile_id parameter is required"}), 400
    
    download_click = request.args.get('download_click', '0')
    device_id = request.args.get('device_id', None)
    device_name = request.args.get('device_name', None)
    jwt = request.args.get('jwt', None)
    
    result = api.get_video_meta(
        user_id=user_id,
        item_id=item_id,
        course_id=course_id,
        tile_id=tile_id,
        download_click=download_click,
        device_id=device_id,
        device_name=device_name,
        jwt=jwt
    )
    return jsonify(result)

@app.route('/refresh', methods=['GET'])
def refresh():
    """Refresh cached data"""
    # Attempt to get fresh CSRF token before fetching
    if not api.csrf_token and not api.get_csrf_token():
        return jsonify({"status": False, "message": "Failed to get CSRF token"}), 500

    result = api.fetch_data()
    if result:
        return jsonify({"status": True, "message": "Data refreshed successfully"})
    return jsonify({"status": False, "message": "Failed to refresh data - upstream API returned empty/HTML response"}), 500

@app.route('/status', methods=['GET'])
def status():
    """API status"""
    return jsonify({
        "status": True,
        "master_cat_id": api.master_cat_id,
        "cat_val_text": api.cat_val_text,
        "cached": api.cached_data is not None,
        "environment": "Vercel Serverless"
    })

@app.route('/browse', methods=['GET'])
def browse():
    """Browse all courses with subjects, chapters, and lessons - includes paid/unenrolled content"""
    course_id = request.args.get('course_id')
    include_chapters = request.args.get('chapters', 'true').lower() == 'true'
    include_lessons = request.args.get('lessons', 'true').lower() == 'true'
    
    result = {"status": True, "data": None}
    
    if course_id:
        # Get subjects for this course
        subjects_result = api.get_tiles_data(course_id)
        if subjects_result.get("status"):
            result["data"] = {
                "course_id": course_id,
                "subjects": subjects_result.get("data", []),
                "subjects_raw": subjects_result.get("tile_input", {})
            }
            
            # Fetch chapters for first subject if requested
            if include_chapters:
                subjects = subjects_result.get("data", [])
                if subjects and len(subjects) > 0:
                    first_subject = subjects[0] if isinstance(subjects, list) else list(subjects.values())[0]
                    subject_id = first_subject.get("subject_id") or first_subject.get("id", 1)
                    
                    chapters_result = api.get_combo_tiles(combo_course_id=course_id, revert_api="1#1#0#1", parent_id=None, tile_id="0", layer=2, page=1, type_value="content")
                    if chapters_result.get("status"):
                        result["data"]["chapters"] = chapters_result.get("data", [])
                        result["data"]["chapters_raw"] = chapters_result.get("base64_encoded_input", "")
            
            # Fetch lessons for first chapter if requested
            if include_lessons and result["data"].get("chapters"):
                chapters = result["data"]["chapters"] if isinstance(result["data"]["chapters"], list) else [result["data"]["chapters"]]
                if chapters:
                    first_chapter = chapters[0] if isinstance(chapters, list) else list(chapters.values())[0]
                    topic_id = first_chapter.get("topic_id") or first_chapter.get("id", "")
                    
                    lessons_result = api.get_layer_three_content(course_id=course_id, subject_id=first_subject.get("subject_id", 1), topic_id=topic_id)
                    if lessons_result.get("status"):
                        result["data"]["lessons"] = lessons_result.get("data", [])
                        result["data"]["lessons_raw"] = lessons_result.get("base64_encoded_input", "")
        else:
            result["status"] = False
            result["message"] = subjects_result.get("message", "Failed to fetch course data")
    else:
        # Just get master categories for browsing
        master_result = api.get_master_cat()
        if master_result.get("status"):
            result["data"] = {"master_categories": master_result.get("data", [])}
        else:
            result["status"] = False
            result["message"] = master_result.get("message", "Failed to fetch master categories")
    
    return jsonify(result)

@app.route('/batch_content', methods=['GET'])
def batch_content():
    """
    Fetch ALL content for a batch: courses → subjects → chapters → lessons
    Works for paid/unenrolled content without requiring login
    
    Query params:
    - batch_id (required): The batch/course ID (e.g., 20067)
    - include_all (optional): true/false, default true - fetch all hierarchical content
    """
    batch_id = request.args.get('batch_id')
    include_all = request.args.get('include_all', 'true').lower() == 'true'
    
    if not batch_id:
        return jsonify({
            "status": False, 
            "message": "batch_id parameter is required",
            "example": "/batch_content?batch_id=20067"
        }), 400
    
    # Fetch all content for the batch
    result = api.fetch_batch_content(batch_id, include_all)
    
    return jsonify(result)

@app.route('/hierarchy', methods=['GET'])
def get_hierarchy():
    """Get full hierarchy: Course → Subject → Chapter → Lesson for a specific course"""
    course_id = request.args.get('course_id', default='11')
    
    hierarchy = {
        "course_id": course_id,
        "subjects": [],
        "chapters": [],
        "lessons": []
    }
    
    # Fetch subjects/tiles for the course
    subjects_result = api.get_tiles_data(course_id)
    if subjects_result.get("status"):
        # Parse subjects from tile data
        tile_data = subjects_result.get("tile_input", {})
        subjects = []
        
        # Handle different response structures
        if isinstance(tile_data, dict):
            # Try common keys that might contain subject data
            for key in ['data', 'tiles', 'subjects', 'content']:
                if key in tile_data:
                    subjects = tile_data[key] if isinstance(tile_data[key], list) else [tile_data[key]]
                    break
            
        hierarchy["subjects"] = subjects if subjects else [tile_data]
    
    # Fetch chapters (layer 2) for the first subject
    combo_result = api.get_combo_tiles(combo_course_id=course_id, revert_api="1#1#0#1")
    if combo_result.get("status"):
        chapters = []
        combo_data = combo_result.get("data", combo_result.get("base64_encoded_input", ""))
        if isinstance(combo_data, list):
            chapters = combo_data
        hierarchy["chapters"] = chapters if chapters else [combo_data] if combo_data else []
    
    return jsonify({"status": True, "hierarchy": hierarchy})

# Vercel Serverless Handler
try:
    from serverless_http import handle_request
    handler = handle_request(app)
except ImportError:
    # Fallback for local development
    def handler(event, context):
        from flask import Response
        import json
        
        path = event.get('path', '/')
        http_method = event.get('httpMethod', 'GET')
        query_params = event.get('queryStringParameters', {}) or {}
        headers = {k.lower(): v for k, v in event.get('headers', {}).items()}
        
        # Create a test request context
        with app.test_request_context(
            path=path,
            method=http_method,
            query_string=query_params,
            headers=headers
        ):
            try:
                # Try to match the route
                from werkzeug.routing import Map, Rule
                url_map = Map([Rule(rule.endpoint, **rule.arguments) 
                             for rule in app.url_map.iter_rules()])
                
                adapter = url_map.bind('')
                endpoint, values = adapter.match(path)
                
                # Call the endpoint function
                func = app.view_functions[endpoint]
                response = func(**values)
                
                return {
                    'statusCode': 200,
                    'headers': {
                        'Content-Type': 'application/json',
                        'Access-Control-Allow-Origin': '*'
                    },
                    'body': json.dumps(response.get_json())
                }
            except Exception as e:
                return {
                    'statusCode': 500,
                    'headers': {
                        'Content-Type': 'application/json',
                        'Access-Control-Allow-Origin': '*'
                    },
                    'body': json.dumps({
                        'status': False,
                        'message': f'Server error: {str(e)}'
                    })
                }

# Local development
if __name__ == '__main__':
    print("🚀 Utkarsh API Server Starting...")
    print("=" * 50)
    print("📡 Fetching initial data...")
    api.fetch_data()
    print("✅ API Ready! Listening on http://localhost:5000")
    # Start Telegram bot if token is configured
    if TELEGRAM_BOT_TOKEN:
        print("🤖 Starting Telegram bot...")
        import asyncio
        try:
            asyncio.run(start_bot())
        except Exception as e:
            print(f"⚠️ Bot start warning: {e}")
    app.run(debug=True, host='0.0.0.0', port=int(os.getenv('FLASK_PORT', 5000)))