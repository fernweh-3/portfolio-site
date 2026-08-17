import os
from flask import Flask, abort, render_template, request, jsonify
from dotenv import load_dotenv
import json
from peewee import *
import datetime
from playhouse.shortcuts import model_to_dict
import re
import logging

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

load_dotenv()
app = Flask(__name__)

if os.getenv("TESTING") == "true":
    print("Running in test mode")
    mydb = SqliteDatabase('file:memory?mode=memory&cache=shared', uri=True)
else:
    mydb = MySQLDatabase(os.getenv("MYSQL_DATABASE"),
        user=os.getenv("MYSQL_USER"),
        password=os.getenv("MYSQL_PASSWORD"),
        host=os.getenv("MYSQL_HOST"),
        port=3306,
        charset='utf8mb4',
        use_unicode=True
    )

class TimelinePost(Model):
    name = CharField()
    email = CharField()
    content = TextField()
    created_at = DateTimeField(default=datetime.datetime.now)
    updated_at = DateTimeField(default=datetime.datetime.now)
    is_approved = BooleanField(default=True)  # For moderation
    
    class Meta:
        database = mydb

mydb.connect()
mydb.create_tables([TimelinePost], safe=True)

@app.route('/api/timeline_post', methods=['POST'])
def create_time_line_post():
    """Create a new timeline post with validation."""
    try:
        name = request.form.get('name', '').strip()
        email = request.form.get('email', '').strip()
        content = request.form.get('content', '').strip()

        # Validate input
        if not name or len(name) < 2:
            logger.warning(f"Invalid name submission: '{name}'")
            return jsonify({"error": "Name is required and must be at least 2 characters"}), 400
        
        # Email validation using regex
        email_pattern = r"^[\w\.-]+@[\w\.-]+\.\w+$"
        if not email or not re.match(email_pattern, email):
            logger.warning(f"Invalid email submission: '{email}'")
            return jsonify({"error": "Valid email is required"}), 400
        
        if not content or len(content) < 1:
            logger.warning(f"Empty content submission from {name}")
            return jsonify({"error": "Content cannot be empty"}), 400

        # Create timeline post
        timeline_post = TimelinePost.create(name=name, email=email, content=content)
        logger.info(f"New timeline post created by {name} (ID: {timeline_post.id})")
        
        return jsonify(model_to_dict(timeline_post)), 201
    
    except Exception as e:
        logger.error(f"Error creating timeline post: {str(e)}")
        return jsonify({"error": "Internal server error"}), 500

@app.route('/api/timeline_post', methods=['GET'])
def get_time_line_posts():
    """Retrieve all timeline posts ordered by creation date (newest first).
    
    Query parameters:
    - page: Page number (default: 1)
    - per_page: Posts per page (default: 10, max: 50)
    """
    try:
        # Get pagination parameters
        page = request.args.get('page', 1, type=int)
        per_page = request.args.get('per_page', 10, type=int)
        
        # Validate pagination parameters
        if page < 1:
            page = 1
        if per_page < 1 or per_page > 50:
            per_page = 10
        
        # Get total count
        total_posts = TimelinePost.select().count()
        
        # Calculate offset
        offset = (page - 1) * per_page
        
        # Get paginated posts
        posts = [model_to_dict(post) for post in TimelinePost.select()
                .order_by(TimelinePost.created_at.desc())
                .offset(offset)
                .limit(per_page)]
        
        logger.info(f"Retrieved {len(posts)} timeline posts (page {page})")
        
        return jsonify({
            'timeline_posts': posts,
            'pagination': {
                'page': page,
                'per_page': per_page,
                'total': total_posts,
                'total_pages': (total_posts + per_page - 1) // per_page
            }
        }), 200
    except Exception as e:
        logger.error(f"Error retrieving timeline posts: {str(e)}")
        return jsonify({'error': 'Failed to retrieve timeline posts'}), 500

@app.route('/api/timeline_post/<int:post_id>', methods=['DELETE'])
def delete_time_line_post(post_id):
    """Delete a timeline post by ID."""
    try:
        post = TimelinePost.get(TimelinePost.id == post_id)
        post.delete_instance()
        logger.info(f"Timeline post deleted (ID: {post_id})")
        return jsonify({'status': 'success', 'message': 'Post deleted successfully.'}), 200
    except TimelinePost.DoesNotExist:
        logger.warning(f"Attempted to delete non-existent post (ID: {post_id})")
        abort(404, description="Post not found.")
    except Exception as e:
        logger.error(f"Error deleting timeline post {post_id}: {str(e)}")
        abort(500, description=f"An error occurred while deleting the post: {str(e)}")

@app.route('/api/timeline_post/<int:post_id>', methods=['PUT'])
def update_time_line_post(post_id):
    """Update a timeline post content. Users can only update their own posts."""
    try:
        post = TimelinePost.get(TimelinePost.id == post_id)
        
        # Get updated content
        content = request.form.get('content', '').strip()
        email = request.form.get('email', '').strip()
        
        # Verify email matches (basic security check)
        if email and email != post.email:
            logger.warning(f"Unauthorized update attempt on post {post_id}")
            return jsonify({'error': 'Email does not match post creator'}), 403
        
        if not content or len(content) < 1:
            return jsonify({'error': 'Content cannot be empty'}), 400
        
        # Update post
        post.content = content
        post.updated_at = datetime.datetime.now()
        post.save()
        
        logger.info(f"Timeline post updated (ID: {post_id})")
        return jsonify(model_to_dict(post)), 200
        
    except TimelinePost.DoesNotExist:
        logger.warning(f"Attempted to update non-existent post (ID: {post_id})")
        abort(404, description="Post not found.")
    except Exception as e:
        logger.error(f"Error updating timeline post {post_id}: {str(e)}")
        abort(500, description=f"An error occurred while updating the post: {str(e)}")

@app.route('/timeline')
def timeline():
    try:
        timeline_posts = [model_to_dict(post) for post in TimelinePost.select().order_by(TimelinePost.created_at.desc())]
        logger.info("Timeline page accessed")
        return render_template('timeline.html', title="Timeline", timeline_posts=timeline_posts, url=os.getenv("URL"))
    except Exception as e:
        logger.error(f"Error loading timeline page: {str(e)}")
        abort(500, description=f"An error occurred while fetching timeline posts: {str(e)}")

@app.route('/health')
def health_check():
    """Health check endpoint for monitoring."""
    try:
        TimelinePost.raw("SELECT 1").execute()
        logger.debug("Health check passed")
        return jsonify({'status': 'OK', 'database': 'connected'}), 200
    except Exception as e:
        logger.error(f"Health check failed: {str(e)}")
        return jsonify({'status': 'ERROR', 'database': 'disconnected', 'error': str(e)}), 500

def load_json_file(filename):
    path = os.path.join(app.root_path, 'data', filename)
    with open(path, 'r') as file:
        return json.load(file)

# Make footer_data accessible globally
@app.context_processor
def inject_footer_data():
    try:
        footer_data = load_json_file('footer.json')
        return dict(footer_data=footer_data)
    except FileNotFoundError:
        logger.warning("Footer data file not found, using empty footer")
        return dict(footer_data={})

@app.route('/')
def index():
    try:
        about = load_json_file('about.json')
        logger.info("Homepage accessed")
        return render_template('index.html', title="Portfolio Site", about=about, url=os.getenv("URL"))
    except FileNotFoundError as e:
        logger.error(f"About data file not found: {str(e)}")
        abort(404, description="About data not found.")
    except Exception as e:
        logger.error(f"Error loading homepage: {str(e)}")
        abort(500, description=f"An error occurred: {str(e)}")

@app.route('/profile')
def profile():
    try:
        profile = load_json_file('profile.json')
        logger.info("Profile page accessed")
        return render_template('profile.html', title="Profile", profile=profile, url=os.getenv("URL"))
    except FileNotFoundError as e:
        logger.error(f"Profile data file not found: {str(e)}")
        abort(404, description="Profile data not found.")
    except Exception as e:
        logger.error(f"Error loading profile page: {str(e)}")
        abort(500, description=f"An error occurred: {str(e)}")
    
@app.route('/map')
def travel_map():
    try:
        API_KEY = os.getenv("API_KEY")
        places = load_json_file('map.json')
        logger.info("Map page accessed")
        return render_template('map.html', title="My Travel Map", places=places, API_KEY=API_KEY, url=os.getenv("URL"))
    except FileNotFoundError as e:
        logger.error(f"Map data file not found: {str(e)}")
        abort(404, description="Map data not found.")
    except Exception as e:
        logger.error(f"Error loading map page: {str(e)}")
        abort(500, description=f"An error occurred: {str(e)}")

@app.route('/hobbies')
def hobbies():
    try:
        hobbies = load_json_file('hobbies.json')
        logger.info("Hobbies page accessed")
        return render_template('hobbies.html', title="Hobbies", hobbies=hobbies, url=os.getenv("URL"))
    except FileNotFoundError as e:
        logger.error(f"Hobbies data file not found: {str(e)}")
        abort(404, description="Hobbies data not found.")
    except Exception as e:
        logger.error(f"Error loading hobbies page: {str(e)}")
        abort(500, description=f"An error occurred: {str(e)}")

# Global error handlers
@app.errorhandler(404)
def not_found(error):
    """Handle 404 Not Found errors."""
    logger.warning(f"404 error: {error.description}")
    return jsonify({'error': error.description or 'Resource not found'}), 404

@app.errorhandler(500)
def internal_error(error):
    """Handle 500 Internal Server errors."""
    logger.error(f"500 error: {error.description}")
    return jsonify({'error': error.description or 'Internal server error'}), 500

@app.errorhandler(400)
def bad_request(error):
    """Handle 400 Bad Request errors."""
    logger.warning(f"400 error: {error.description}")
    return jsonify({'error': error.description or 'Bad request'}), 400

# Application startup logging
if __name__ != '__main__':
    logger.info("Portfolio site application initialized successfully")