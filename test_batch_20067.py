#!/usr/bin/env python3
"""
Test script for fetching batch 20067 content
"""
import sys
import json
sys.path.insert(0, '/home/user/project/utkarsh-vercel/api')

import importlib.util
spec = importlib.util.spec_from_file_location("index", "/home/user/project/utkarsh-vercel/api/index.py")
module = importlib.util.module_from_spec(spec)
spec.loader.exec_module(module)

def test_batch_fetch():
    """Test fetching batch 20067 content"""
    print("=" * 60)
    print("Testing Batch Content Fetcher")
    print("=" * 60)
    print()
    
    # Initialize API
    api = module.UtkarshAPI()
    print()
    
    # Test fetching batch 20067
    batch_id = "20067"
    print(f"Fetching batch {batch_id}...")
    print()
    
    result = api.fetch_batch_content(batch_id, include_all=True)
    
    print()
    print("=" * 60)
    print("Results:")
    print("=" * 60)
    print()
    
    # Display summary
    summary = result.get("content_summary", {})
    print(f"Status: {result.get('status')}")
    print(f"Batch ID: {result.get('batch_id')}")
    print(f"Total Courses: {summary.get('total_courses', 0)}")
    print(f"Total Subjects: {summary.get('total_subjects', 0)}")
    print(f"Total Chapters: {summary.get('total_chapters', 0)}")
    print(f"Total Lessons: {summary.get('total_lessons', 0)}")
    print()
    
    # Show courses if any
    courses = result.get("courses", [])
    if courses:
        print(f"First 3 courses:")
        for i, course in enumerate(courses[:3]):
            if isinstance(course, dict):
                print(f"  {i+1}. {course.get('course_name', course.get('name', 'Unknown'))}")
            else:
                print(f"  {i+1}. {course}")
    else:
        print("No courses found in response")
    
    print()
    print("=" * 60)
    print("Raw Result (first 1000 chars):")
    print("=" * 60)
    print(json.dumps(result, indent=2, default=str)[:1000])

if __name__ == "__main__":
    test_batch_fetch()