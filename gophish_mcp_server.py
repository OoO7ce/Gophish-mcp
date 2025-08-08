#!/usr/bin/env python3
"""
Gophish MCP Server based on fastmcp
"""
import os
import json
import urllib.request
from typing import List, Dict, Any
from mcp.server.fastmcp import FastMCP

mcp = FastMCP("Gophish MCP Server")
GOPHISH_API_KEY = os.environ.get('GOPHISH_API_KEY')
GOPHISH_HOST = os.environ.get('GOPHISH_HOST', 'https://localhost:3333')

def call_gophish_api(path: str, method: str = "GET", data: Any = None) -> Any:
    url = f"{GOPHISH_HOST}{path}"
    req = urllib.request.Request(url)
    req.add_header('Authorization', f'Bearer {GOPHISH_API_KEY}')
    if data is not None:
        req.data = json.dumps(data).encode('utf-8')
        req.add_header('Content-Type', 'application/json')
    req.method = method
    import ssl
    context = ssl.create_default_context()
    context.check_hostname = False
    context.verify_mode = ssl.CERT_NONE
    try:
        with urllib.request.urlopen(req, context=context) as response:
            return json.loads(response.read().decode('utf-8'))
    except urllib.error.HTTPError as e:
        error_body = e.read().decode('utf-8') if hasattr(e, 'read') else str(e)
        return {"error": f"HTTP {e.code}: {error_body}"}
    except Exception as e:
        return {"error": str(e)}

# Campaign Management
@mcp.tool()
def get_campaigns() -> Any:
    """Get all campaigns"""
    return call_gophish_api("/api/campaigns/")

@mcp.tool()
def create_campaign(name: str, groups: List[str], template_name: str, page_name: str, smtp_name: str, url: str, 
                   launch_date: str = None, send_by_date: str = None) -> Any:
    """Create a new campaign"""
    data = {
        "name": name,
        "groups": [{"name": g} for g in groups],
        "template": {"name": template_name},
        "page": {"name": page_name},
        "smtp": {"name": smtp_name},
        "url": url
    }
    
    # 添加可选的时间调度参数
    if launch_date:
        data["launch_date"] = launch_date
    if send_by_date:
        data["send_by_date"] = send_by_date
        
    return call_gophish_api("/api/campaigns/", method="POST", data=data)

@mcp.tool()
def get_campaign_stats(campaign_id: int) -> Any:
    """Get campaign statistics"""
    return call_gophish_api(f"/api/campaigns/{campaign_id}/summary")

@mcp.tool()
def get_campaign_results(campaign_id: int) -> Any:
    """Get campaign results"""
    return call_gophish_api(f"/api/campaigns/{campaign_id}/results")

@mcp.tool()
def delete_campaign(campaign_id: int) -> Any:
    """Delete a campaign"""
    return call_gophish_api(f"/api/campaigns/{campaign_id}", method="DELETE")

@mcp.tool()
def complete_campaign(campaign_id: int) -> Any:
    """Complete a campaign"""
    return call_gophish_api(f"/api/campaigns/{campaign_id}/complete", method="POST")

@mcp.tool()
def get_campaign_by_id(campaign_id: int) -> Any:
    """Get campaign by ID"""
    return call_gophish_api(f"/api/campaigns/{campaign_id}")

# Group Management
@mcp.tool()
def get_groups() -> Any:
    """Get all groups"""
    return call_gophish_api("/api/groups/")

@mcp.tool()
def create_group(name: str, users: List[Dict[str, Any]]) -> Any:
    """Create a new group"""
    data = {
        "name": name,
        "targets": users
    }
    return call_gophish_api("/api/groups/", method="POST", data=data)

@mcp.tool()
def update_group(group_id: int, name: str, users: List[Dict[str, Any]]) -> Any:
    """Update a group"""
    data = {
        "name": name,
        "targets": users
    }
    return call_gophish_api(f"/api/groups/{group_id}", method="PUT", data=data)

@mcp.tool()
def delete_group(group_id: int) -> Any:
    """Delete a group"""
    return call_gophish_api(f"/api/groups/{group_id}", method="DELETE")

@mcp.tool()
def get_group_by_id(group_id: int) -> Any:
    """Get group by ID"""
    return call_gophish_api(f"/api/groups/{group_id}")

@mcp.tool()
def get_groups_summary() -> Any:
    """Get groups summary"""
    return call_gophish_api("/api/groups/summary")

@mcp.tool()
def get_group_summary(group_id: int) -> Any:
    """Get group summary"""
    return call_gophish_api(f"/api/groups/{group_id}/summary")

@mcp.tool()
def import_group(csv_file_path: str) -> Any:
    """Import group from CSV file"""
    # 注意：这个功能需要文件上传，可能需要特殊处理
    # 这里提供一个基础实现，实际使用时可能需要调整
    return call_gophish_api("/api/import/group", method="POST")

# Template Management
@mcp.tool()
def get_templates() -> Any:
    """Get all templates"""
    return call_gophish_api("/api/templates/")

@mcp.tool()
def create_template(name: str, html: str, subject: str, text: str = "") -> Any:
    """Create a new template"""
    data = {
        "name": name,
        "html": html,
        "subject": subject,
        "text": text
    }
    return call_gophish_api("/api/templates/", method="POST", data=data)

@mcp.tool()
def update_template(template_id: int, name: str, html: str, subject: str, text: str = "") -> Any:
    """Update a template"""
    data = {
        "name": name,
        "html": html,
        "subject": subject,
        "text": text
    }
    return call_gophish_api(f"/api/templates/{template_id}", method="PUT", data=data)

@mcp.tool()
def delete_template(template_id: int) -> Any:
    """Delete a template"""
    return call_gophish_api(f"/api/templates/{template_id}", method="DELETE")

@mcp.tool()
def get_template_by_id(template_id: int) -> Any:
    """Get template by ID"""
    return call_gophish_api(f"/api/templates/{template_id}")

@mcp.tool()
def import_template(content: str, convert_links: bool = True) -> Any:
    """Import an email as a template"""
    data = {
        "content": content,
        "convert_links": convert_links
    }
    return call_gophish_api("/api/import/email", method="POST", data=data)

# Page Management
@mcp.tool()
def get_pages() -> Any:
    """Get all pages"""
    return call_gophish_api("/api/pages/")

@mcp.tool()
def create_page(name: str, html: str, capture_credentials: bool = True, capture_passwords: bool = False, redirect_url: str = "") -> Any:
    """Create a new page"""
    data = {
        "name": name,
        "html": html,
        "capture_credentials": capture_credentials,
        "capture_passwords": capture_passwords,
        "redirect_url": redirect_url
    }
    return call_gophish_api("/api/pages/", method="POST", data=data)

@mcp.tool()
def update_page(page_id: int, name: str, html: str, capture_credentials: bool = True, capture_passwords: bool = False, redirect_url: str = "") -> Any:
    """Update a page"""
    data = {
        "name": name,
        "html": html,
        "capture_credentials": capture_credentials,
        "capture_passwords": capture_passwords,
        "redirect_url": redirect_url
    }
    return call_gophish_api(f"/api/pages/{page_id}", method="PUT", data=data)

@mcp.tool()
def delete_page(page_id: int) -> Any:
    """Delete a page"""
    return call_gophish_api(f"/api/pages/{page_id}", method="DELETE")

@mcp.tool()
def get_page_by_id(page_id: int) -> Any:
    """Get page by ID"""
    return call_gophish_api(f"/api/pages/{page_id}")

@mcp.tool()
def import_site(url: str, include_resources: bool = False) -> Any:
    """Import a website as a landing page"""
    data = {
        "url": url,
        "include_resources": include_resources
    }
    return call_gophish_api("/api/import/site", method="POST", data=data)

# SMTP Management
@mcp.tool()
def get_smtp_profiles() -> Any:
    """Get all SMTP profiles"""
    return call_gophish_api("/api/smtp/")

@mcp.tool()
def create_smtp_profile(name: str, host: str, port: int, username: str, password: str, from_address: str, ignore_cert_errors: bool = False) -> Any:
    """Create a new SMTP profile"""
    data = {
        "name": name,
        "host": host,
        "port": port,
        "username": username,
        "password": password,
        "from_address": from_address,
        "ignore_cert_errors": ignore_cert_errors
    }
    return call_gophish_api("/api/smtp/", method="POST", data=data)

@mcp.tool()
def update_smtp_profile(smtp_id: int, name: str, host: str, port: int, username: str, password: str, from_address: str, ignore_cert_errors: bool = False) -> Any:
    """Update an SMTP profile"""
    data = {
        "name": name,
        "host": host,
        "port": port,
        "username": username,
        "password": password,
        "from_address": from_address,
        "ignore_cert_errors": ignore_cert_errors
    }
    return call_gophish_api(f"/api/smtp/{smtp_id}", method="PUT", data=data)

@mcp.tool()
def delete_smtp_profile(smtp_id: int) -> Any:
    """Delete an SMTP profile"""
    return call_gophish_api(f"/api/smtp/{smtp_id}", method="DELETE")

@mcp.tool()
def get_smtp_profile_by_id(smtp_id: int) -> Any:
    """Get SMTP profile by ID"""
    return call_gophish_api(f"/api/smtp/{smtp_id}")

# User Management
@mcp.tool()
def get_users() -> Any:
    """Get all users"""
    return call_gophish_api("/api/users/")

@mcp.tool()
def get_user_by_id(user_id: int) -> Any:
    """Get user by ID"""
    return call_gophish_api(f"/api/users/{user_id}")

@mcp.tool()
def create_user(username: str, password: str, role: str = "user") -> Any:
    """Create a new user"""
    data = {"username": username, "password": password, "role": role}
    return call_gophish_api("/api/users/", method="POST", data=data)

@mcp.tool()
def update_user(user_id: int, username: str = None, password: str = None, role: str = None) -> Any:
    """Update a user"""
    data = {}
    if username is not None:
        data["username"] = username
    if password is not None:
        data["password"] = password
    if role is not None:
        data["role"] = role
    return call_gophish_api(f"/api/users/{user_id}", method="PUT", data=data)

@mcp.tool()
def delete_user(user_id: int) -> Any:
    """Delete a user"""
    return call_gophish_api(f"/api/users/{user_id}", method="DELETE")

@mcp.tool()
def reset_api_key() -> Any:
    """Reset API key"""
    return call_gophish_api("/api/settings/reset_api_key", method="POST")

if __name__ == "__main__":
    mcp.run(transport="stdio")