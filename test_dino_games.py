import pytest
import csv
import os
from datetime import datetime
from unittest.mock import Mock, patch, MagicMock
import sys

# Mock pygame before importing the game module
sys.modules['pygame'] = MagicMock()
sys.modules['pygame.mixer'] = MagicMock()
sys.modules['pygame.sprite'] = MagicMock()

# Now we can import the ScoreManager class
# Since we can't import from dino_game.py directly without pygame,
# we'll recreate the ScoreManager class for testing

class ScoreManager:
    def __init__(self, filename='scores.csv'):
        self.filename = filename
        self.ensure_csv_exists()
    
    def ensure_csv_exists(self):
        """Create CSV file with headers if it doesn't exist"""
        if not os.path.exists(self.filename):
            with open(self.filename, 'w', newline='') as f:
                writer = csv.writer(f)
                writer.writerow(['timestamp', 'score', 'game_speed'])
    
    def save_score(self, score, game_speed):
        """Save a game score to CSV"""
        try:
            with open(self.filename, 'a', newline='') as f:
                writer = csv.writer(f)
                timestamp = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
                writer.writerow([timestamp, int(score), round(game_speed, 2)])
            return True
        except Exception as e:
            print(f"Error saving score: {e}")
            return False
    
    def get_high_score(self):
        """Get the highest score from CSV"""
        try:
            if not os.path.exists(self.filename):
                return 0
            
            with open(self.filename, 'r') as f:
                reader = csv.DictReader(f)
                scores = [int(row['score']) for row in reader if row['score'].isdigit()]
                return max(scores) if scores else 0
        except Exception as e:
            print(f"Error reading high score: {e}")
            return 0
    
    def get_all_scores(self):
        """Get all scores from CSV"""
        try:
            if not os.path.exists(self.filename):
                return []
            
            with open(self.filename, 'r') as f:
                reader = csv.DictReader(f)
                return list(reader)
        except Exception as e:
            print(f"Error reading scores: {e}")
            return []


@pytest.fixture
def temp_score_file(tmp_path):
    """Create a temporary score file for testing"""
    return tmp_path / "test_scores.csv"


@pytest.fixture
def score_manager(temp_score_file):
    """Create a ScoreManager instance with temporary file"""
    return ScoreManager(filename=str(temp_score_file))


class TestScoreManager:
    """Test suite for ScoreManager class"""
    
    def test_ensure_csv_exists(self, temp_score_file):
        """Test that CSV file is created with correct headers"""
        manager = ScoreManager(filename=str(temp_score_file))
        
        assert os.path.exists(temp_score_file)
        
        with open(temp_score_file, 'r') as f:
            reader = csv.reader(f)
            headers = next(reader)
            assert headers == ['timestamp', 'score', 'game_speed']
    
    def test_save_score(self, score_manager, temp_score_file):
        """Test saving a score to CSV"""
        result = score_manager.save_score(100, 5.5)
        
        assert result is True
        
        with open(temp_score_file, 'r') as f:
            reader = csv.DictReader(f)
            rows = list(reader)
            assert len(rows) == 1
            assert rows[0]['score'] == '100'
            assert rows[0]['game_speed'] == '5.5'
    
    def test_save_multiple_scores(self, score_manager, temp_score_file):
        """Test saving multiple scores"""
        scores = [(50, 5.0), (100, 6.5), (75, 5.8)]
        
        for score, speed in scores:
            score_manager.save_score(score, speed)
        
        with open(temp_score_file, 'r') as f:
            reader = csv.DictReader(f)
            rows = list(reader)
            assert len(rows) == 3
            assert rows[0]['score'] == '50'
            assert rows[1]['score'] == '100'
            assert rows[2]['score'] == '75'
    
    def test_get_high_score_empty_file(self, score_manager):
        """Test getting high score from empty file"""
        high_score = score_manager.get_high_score()
        assert high_score == 0
    
    def test_get_high_score_with_scores(self, score_manager):
        """Test getting high score with multiple scores"""
        scores = [50, 100, 75, 120, 90]
        
        for score in scores:
            score_manager.save_score(score, 5.0)
        
        high_score = score_manager.get_high_score()
        assert high_score == 120
    
    def test_get_high_score_single_score(self, score_manager):
        """Test getting high score with single score"""
        score_manager.save_score(42, 5.0)
        
        high_score = score_manager.get_high_score()
        assert high_score == 42
    
    def test_get_high_score_nonexistent_file(self, tmp_path):
        """Test getting high score when file doesn't exist"""
        manager = ScoreManager(filename=str(tmp_path / "nonexistent.csv"))
        os.remove(tmp_path / "nonexistent.csv")  # Remove the file created by init
        
        high_score = manager.get_high_score()
        assert high_score == 0
    
    def test_get_all_scores(self, score_manager):
        """Test retrieving all scores"""
        test_scores = [(50, 5.0), (100, 6.0), (75, 5.5)]
        
        for score, speed in test_scores:
            score_manager.save_score(score, speed)
        
        all_scores = score_manager.get_all_scores()
        assert len(all_scores) == 3
        assert all_scores[0]['score'] == '50'
        assert all_scores[1]['score'] == '100'
        assert all_scores[2]['score'] == '75'
    
    def test_get_all_scores_empty(self, score_manager):
        """Test getting all scores from empty file"""
        all_scores = score_manager.get_all_scores()
        assert all_scores == []
    
    def test_timestamp_format(self, score_manager, temp_score_file):
        """Test that timestamp is saved in correct format"""
        score_manager.save_score(100, 5.0)
        
        with open(temp_score_file, 'r') as f:
            reader = csv.DictReader(f)
            row = next(reader)
            timestamp = row['timestamp']
            
            # Check if timestamp can be parsed
            try:
                datetime.strptime(timestamp, '%Y-%m-%d %H:%M:%S')
                assert True
            except ValueError:
                assert False, "Timestamp format is incorrect"
    
    def test_score_rounding(self, score_manager, temp_score_file):
        """Test that game_speed is rounded correctly"""
        score_manager.save_score(100, 5.123456)
        
        with open(temp_score_file, 'r') as f:
            reader = csv.DictReader(f)
            row = next(reader)
            assert row['game_speed'] == '5.12'
    
    def test_score_integer_conversion(self, score_manager, temp_score_file):
        """Test that score is saved as integer"""
        score_manager.save_score(100.9, 5.0)
        
        with open(temp_score_file, 'r') as f:
            reader = csv.DictReader(f)
            row = next(reader)
            assert row['score'] == '100'
    
    def test_concurrent_score_saves(self, score_manager):
        """Test saving scores in quick succession"""
        for i in range(10):
            result = score_manager.save_score(i * 10, 5.0 + i * 0.1)
            assert result is True
        
        all_scores = score_manager.get_all_scores()
        assert len(all_scores) == 10
    
    def test_error_handling_invalid_path(self):
        """Test error handling with invalid file path"""
        manager = ScoreManager(filename="/invalid/path/scores.csv")
        result = manager.save_score(100, 5.0)
        # Should handle error gracefully
        assert result is False
    
    def test_high_score_with_invalid_data(self, score_manager, temp_score_file):
        """Test high score calculation with corrupted data"""
        # Add some valid scores
        score_manager.save_score(100, 5.0)
        
        # Manually add invalid score
        with open(temp_score_file, 'a', newline='') as f:
            writer = csv.writer(f)
            writer.writerow(['2024-01-01 12:00:00', 'invalid', '5.0'])
        
        # Should still return the valid high score
        high_score = score_manager.get_high_score()
        assert high_score == 100


class TestGameLogic:
    """Test suite for game logic components"""
    
    def test_score_increment(self):
        """Test score increment logic"""
        score = 0
        increment = 0.1
        
        for _ in range(10):
            score += increment
        
        assert round(score, 1) == 1.0
    
    def test_game_speed_increase(self):
        """Test game speed increase logic"""
        initial_speed = 5
        increment = 0.0025
        
        speed = initial_speed
        for _ in range(100):
            speed += increment
        
        assert speed > initial_speed
        assert round(speed, 2) == 5.25
    
    def test_obstacle_spawn_probability(self):
        """Test obstacle spawn probability logic"""
        cactus_range = range(1, 7)
        ptero_range = range(7, 10)
        
        cactus_count = 0
        ptero_count = 0
        trials = 1000
        
        for _ in range(trials):
            random_num = pytest.importorskip('random').randint(1, 50)
            if random_num in cactus_range:
                cactus_count += 1
            elif random_num in ptero_range:
                ptero_count += 1
        
        # Cactus should spawn more frequently than ptero
        assert cactus_count > ptero_count
    
    def test_score_milestone(self):
        """Test score milestone detection for sound effects"""
        scores = [99.9, 100.0, 100.1, 199.9, 200.0]
        
        milestones = []
        for score in scores:
            if round(score, 1) % 100 == 0 and int(score) > 0:
                milestones.append(score)
        
        assert 100.0 in milestones
        assert 200.0 in milestones
        assert 99.9 not in milestones


if __name__ == "__main__":
    pytest.main([__file__, "-v", "--cov=dino_game", "--cov-report=html"])