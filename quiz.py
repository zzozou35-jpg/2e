import discord
from discord import app_commands
from discord.ext import commands
import json
import random
from pathlib import Path
from typing import Literal

class QuizGame:
    """Quiz game session"""
    def __init__(self, user_id, language):
        self.user_id = user_id
        self.language = language
        self.score = 0
        self.question_count = 0
        self.max_questions = 10
        self.current_question = None
        self.used_questions = []
    
    def is_finished(self):
        return self.question_count >= self.max_questions

class Quiz(commands.Cog):
    """Bilingual Quiz Game System (Arabic & English)"""
    
    def __init__(self, bot):
        self.bot = bot
        self.active_games = {}  # user_id -> QuizGame
        self.questions = self.load_questions()
        self.leaderboard = self.load_leaderboard()
    
    def load_questions(self):
        """Load quiz questions from JSON"""
        questions_file = Path('data/questions.json')
        
        if questions_file.exists():
            with open(questions_file, 'r', encoding='utf-8') as f:
                return json.load(f)
        else:
            # Create default questions
            default_questions = {
                "english": [
                    {
                        "question": "What year was Minecraft released?",
                        "options": ["2009", "2010", "2011", "2012"],
                        "correct": 0
                    },
                    {
                        "question": "Which game series features the character Master Chief?",
                        "options": ["Call of Duty", "Halo", "Destiny", "Titanfall"],
                        "correct": 1
                    },
                    {
                        "question": "What is the best-selling video game of all time?",
                        "options": ["Tetris", "Minecraft", "GTA V", "Wii Sports"],
                        "correct": 1
                    },
                    {
                        "question": "In which game would you find the character 'Ezio Auditore'?",
                        "options": ["Assassin's Creed", "God of War", "Dark Souls", "Witcher"],
                        "correct": 0
                    },
                    {
                        "question": "What company developed Fortnite?",
                        "options": ["Activision", "Epic Games", "Riot Games", "Blizzard"],
                        "correct": 1
                    },
                    {
                        "question": "Which game features the Battle Royale mode 'Warzone'?",
                        "options": ["Battlefield", "Apex Legends", "Call of Duty", "PUBG"],
                        "correct": 2
                    },
                    {
                        "question": "What is the main currency in Roblox?",
                        "options": ["V-Bucks", "Robux", "Coins", "Credits"],
                        "correct": 1
                    },
                    {
                        "question": "Which game series is known for the phrase 'It's-a me, Mario!'?",
                        "options": ["Sonic", "Super Mario", "Donkey Kong", "Kirby"],
                        "correct": 1
                    },
                    {
                        "question": "What year was the first PlayStation console released?",
                        "options": ["1994", "1995", "1996", "1997"],
                        "correct": 0
                    },
                    {
                        "question": "Which game features characters like Pikachu and Charizard?",
                        "options": ["Digimon", "Pokemon", "Yo-kai Watch", "Monster Hunter"],
                        "correct": 1
                    },
                    {
                        "question": "What is the maximum level in Among Us?",
                        "options": ["50", "99", "100", "No level system"],
                        "correct": 3
                    },
                    {
                        "question": "Which game has a mode called 'Creative Mode'?",
                        "options": ["Minecraft", "Terraria", "Roblox", "All of the above"],
                        "correct": 3
                    },
                    {
                        "question": "Who is the main antagonist in The Legend of Zelda series?",
                        "options": ["Bowser", "Ganondorf", "Sephiroth", "Ridley"],
                        "correct": 1
                    },
                    {
                        "question": "What game popularized the Battle Royale genre?",
                        "options": ["Fortnite", "PUBG", "Apex Legends", "H1Z1"],
                        "correct": 1
                    },
                    {
                        "question": "Which company owns League of Legends?",
                        "options": ["Tencent", "Riot Games", "Valve", "Blizzard"],
                        "correct": 1
                    }
                ],
                "arabic": [
                    {
                        "question": "في أي عام تم إصدار لعبة ماينكرافت؟",
                        "options": ["2009", "2010", "2011", "2012"],
                        "correct": 0
                    },
                    {
                        "question": "أي سلسلة ألعاب تحتوي على شخصية Master Chief؟",
                        "options": ["Call of Duty", "Halo", "Destiny", "Titanfall"],
                        "correct": 1
                    },
                    {
                        "question": "ما هي اللعبة الأكثر مبيعاً في التاريخ؟",
                        "options": ["Tetris", "Minecraft", "GTA V", "Wii Sports"],
                        "correct": 1
                    },
                    {
                        "question": "في أي لعبة تجد شخصية 'إيزيو أوديتوري'؟",
                        "options": ["Assassin's Creed", "God of War", "Dark Souls", "Witcher"],
                        "correct": 0
                    },
                    {
                        "question": "أي شركة طورت لعبة فورتنايت؟",
                        "options": ["Activision", "Epic Games", "Riot Games", "Blizzard"],
                        "correct": 1
                    },
                    {
                        "question": "أي لعبة تحتوي على وضع Battle Royale يسمى 'Warzone'؟",
                        "options": ["Battlefield", "Apex Legends", "Call of Duty", "PUBG"],
                        "correct": 2
                    },
                    {
                        "question": "ما هي العملة الرئيسية في لعبة Roblox؟",
                        "options": ["V-Bucks", "Robux", "Coins", "Credits"],
                        "correct": 1
                    },
                    {
                        "question": "أي سلسلة ألعاب معروفة بعبارة 'It's-a me, Mario!'؟",
                        "options": ["Sonic", "Super Mario", "Donkey Kong", "Kirby"],
                        "correct": 1
                    },
                    {
                        "question": "في أي عام تم إصدار أول جهاز PlayStation؟",
                        "options": ["1994", "1995", "1996", "1997"],
                        "correct": 0
                    },
                    {
                        "question": "أي لعبة تحتوي على شخصيات مثل بيكاتشو وتشاريزارد؟",
                        "options": ["Digimon", "Pokemon", "Yo-kai Watch", "Monster Hunter"],
                        "correct": 1
                    },
                    {
                        "question": "ما هو أقصى مستوى في لعبة Among Us؟",
                        "options": ["50", "99", "100", "لا يوجد نظام مستويات"],
                        "correct": 3
                    },
                    {
                        "question": "أي لعبة لديها وضع يسمى 'Creative Mode'؟",
                        "options": ["Minecraft", "Terraria", "Roblox", "جميع ما سبق"],
                        "correct": 3
                    },
                    {
                        "question": "من هو الشرير الرئيسي في سلسلة The Legend of Zelda؟",
                        "options": ["Bowser", "Ganondorf", "Sephiroth", "Ridley"],
                        "correct": 1
                    },
                    {
                        "question": "أي لعبة جعلت نوع Battle Royale مشهوراً؟",
                        "options": ["Fortnite", "PUBG", "Apex Legends", "H1Z1"],
                        "correct": 1
                    },
                    {
                        "question": "أي شركة تملك لعبة League of Legends؟",
                        "options": ["Tencent", "Riot Games", "Valve", "Blizzard"],
                        "correct": 1
                    }
                ]
            }
            
            # Save default questions
            Path('data').mkdir(exist_ok=True)
            with open(questions_file, 'w', encoding='utf-8') as f:
                json.dump(default_questions, f, ensure_ascii=False, indent=4)
            
            return default_questions
    
    def load_leaderboard(self):
        """Load leaderboard from file"""
        leaderboard_file = Path('data/leaderboard.json')
        
        if leaderboard_file.exists():
            with open(leaderboard_file, 'r', encoding='utf-8') as f:
                return json.load(f)
        return {}
    
    def save_leaderboard(self):
        """Save leaderboard to file"""
        with open('data/leaderboard.json', 'w', encoding='utf-8') as f:
            json.dump(self.leaderboard, f, indent=4)
    
    def get_next_question(self, game: QuizGame):
        """Get next random question"""
        available = [q for i, q in enumerate(self.questions[game.language]) 
                    if i not in game.used_questions]
        
        if not available:
            return None
        
        question = random.choice(available)
        question_index = self.questions[game.language].index(question)
        game.used_questions.append(question_index)
        game.current_question = question
        
        return question
    
    @app_commands.command(name="quiz", description="Start a gaming quiz (English or Arabic)")
    @app_commands.describe(language="Choose quiz language")
    async def quiz_start(
        self, 
        interaction: discord.Interaction, 
        language: Literal["English", "Arabic"]
    ):
        """Start a quiz game"""
        user_id = interaction.user.id
        
        # Check if user already has an active game
        if user_id in self.active_games:
            await interaction.response.send_message(
                "❌ You already have an active quiz! Use `/quiz answer` to continue or `/quiz stop` to end it.",
                ephemeral=True
            )
            return
        
        # Create new game
        lang_code = "english" if language == "English" else "arabic"
        game = QuizGame(user_id, lang_code)
        self.active_games[user_id] = game
        
        # Get first question
        question = self.get_next_question(game)
        if not question:
            await interaction.response.send_message("❌ No questions available!", ephemeral=True)
            return
        
        game.question_count += 1
        
        # Create embed
        if lang_code == "english":
            embed = discord.Embed(
                title="🎮 Gaming Quiz - English",
                description=f"**Question {game.question_count}/{game.max_questions}**\n\n{question['question']}",
                color=discord.Color.blue()
            )
            embed.add_field(name="Score", value=f"⭐ {game.score} points", inline=False)
            
            for i, option in enumerate(question['options']):
                embed.add_field(name=f"Option {i+1}", value=option, inline=True)
            
            embed.set_footer(text="Use /quiz answer <number> to answer!")
        else:
            embed = discord.Embed(
                title="🎮 اختبار الألعاب - عربي",
                description=f"**السؤال {game.question_count}/{game.max_questions}**\n\n{question['question']}",
                color=discord.Color.blue()
            )
            embed.add_field(name="النقاط", value=f"⭐ {game.score} نقطة", inline=False)
            
            for i, option in enumerate(question['options']):
                embed.add_field(name=f"خيار {i+1}", value=option, inline=True)
            
            embed.set_footer(text="استخدم /quiz answer <رقم> للإجابة!")
        
        await interaction.response.send_message(embed=embed)
    
    @app_commands.command(name="answer", description="Answer the current quiz question")
    @app_commands.describe(option="Your answer (1, 2, 3, or 4)")
    async def quiz_answer(self, interaction: discord.Interaction, option: int):
        """Answer a quiz question"""
        user_id = interaction.user.id
        
        # Check if user has an active game
        if user_id not in self.active_games:
            await interaction.response.send_message(
                "❌ You don't have an active quiz! Start one with `/quiz`",
                ephemeral=True
            )
            return
        
        game = self.active_games[user_id]
        
        if not game.current_question:
            await interaction.response.send_message("❌ No active question!", ephemeral=True)
            return
        
        # Validate answer
        if option < 1 or option > 4:
            await interaction.response.send_message("❌ Please choose 1, 2, 3, or 4!", ephemeral=True)
            return
        
        # Check answer
        correct = game.current_question['correct']
        is_correct = (option - 1) == correct
        
        if is_correct:
            game.score += 10
            result_emoji = "✅"
            result_text = "Correct!" if game.language == "english" else "إجابة صحيحة!"
            result_color = discord.Color.green()
        else:
            result_emoji = "❌"
            result_text = f"Wrong! Correct answer: {correct + 1}" if game.language == "english" else f"خطأ! الإجابة الصحيحة: {correct + 1}"
            result_color = discord.Color.red()
        
        # Create result embed
        embed = discord.Embed(
            title=f"{result_emoji} {result_text}",
            description=game.current_question['question'],
            color=result_color
        )
        embed.add_field(
            name="Correct Answer" if game.language == "english" else "الإجابة الصحيحة",
            value=game.current_question['options'][correct],
            inline=False
        )
        embed.add_field(
            name="Score" if game.language == "english" else "النقاط",
            value=f"⭐ {game.score} points" if game.language == "english" else f"⭐ {game.score} نقطة",
            inline=False
        )
        
        await interaction.response.send_message(embed=embed)
        
        # Check if game is finished
        if game.is_finished():
            await self.end_game(interaction.channel, game, interaction.user)
        else:
            # Get next question
            question = self.get_next_question(game)
            game.question_count += 1
            
            if game.language == "english":
                embed = discord.Embed(
                    title="🎮 Gaming Quiz - English",
                    description=f"**Question {game.question_count}/{game.max_questions}**\n\n{question['question']}",
                    color=discord.Color.blue()
                )
                embed.add_field(name="Score", value=f"⭐ {game.score} points", inline=False)
                
                for i, option in enumerate(question['options']):
                    embed.add_field(name=f"Option {i+1}", value=option, inline=True)
                
                embed.set_footer(text="Use /answer <number> to answer!")
            else:
                embed = discord.Embed(
                    title="🎮 اختبار الألعاب - عربي",
                    description=f"**السؤال {game.question_count}/{game.max_questions}**\n\n{question['question']}",
                    color=discord.Color.blue()
                )
                embed.add_field(name="النقاط", value=f"⭐ {game.score} نقطة", inline=False)
                
                for i, option in enumerate(question['options']):
                    embed.add_field(name=f"خيار {i+1}", value=option, inline=True)
                
                embed.set_footer(text="استخدم /answer <رقم> للإجابة!")
            
            await interaction.channel.send(embed=embed)
    
    async def end_game(self, channel, game: QuizGame, user):
        """End the quiz game and show results"""
        # Remove from active games
        if user.id in self.active_games:
            del self.active_games[user.id]
        
        # Update leaderboard
        user_id_str = str(user.id)
        if user_id_str not in self.leaderboard:
            self.leaderboard[user_id_str] = {
                "username": str(user),
                "total_score": 0,
                "games_played": 0,
                "high_score": 0
            }
        
        self.leaderboard[user_id_str]["total_score"] += game.score
        self.leaderboard[user_id_str]["games_played"] += 1
        if game.score > self.leaderboard[user_id_str]["high_score"]:
            self.leaderboard[user_id_str]["high_score"] = game.score
        
        self.save_leaderboard()
        
        # Create final embed
        percentage = (game.score / (game.max_questions * 10)) * 100
        
        if game.language == "english":
            embed = discord.Embed(
                title="🏆 Quiz Completed!",
                description=f"Great job, {user.mention}!",
                color=discord.Color.gold()
            )
            embed.add_field(name="Final Score", value=f"⭐ {game.score}/{game.max_questions * 10} points", inline=False)
            embed.add_field(name="Percentage", value=f"📊 {percentage:.1f}%", inline=False)
            embed.add_field(name="High Score", value=f"🥇 {self.leaderboard[user_id_str]['high_score']} points", inline=True)
            embed.add_field(name="Games Played", value=f"🎮 {self.leaderboard[user_id_str]['games_played']}", inline=True)
            embed.set_footer(text="Play again with /quiz!")
        else:
            embed = discord.Embed(
                title="🏆 اكتمل الاختبار!",
                description=f"أحسنت، {user.mention}!",
                color=discord.Color.gold()
            )
            embed.add_field(name="النتيجة النهائية", value=f"⭐ {game.score}/{game.max_questions * 10} نقطة", inline=False)
            embed.add_field(name="النسبة المئوية", value=f"📊 {percentage:.1f}%", inline=False)
            embed.add_field(name="أعلى نتيجة", value=f"🥇 {self.leaderboard[user_id_str]['high_score']} نقطة", inline=True)
            embed.add_field(name="الألعاب المُلعوبة", value=f"🎮 {self.leaderboard[user_id_str]['games_played']}", inline=True)
            embed.set_footer(text="العب مرة أخرى باستخدام /quiz!")
        
        await channel.send(embed=embed)
    
    @app_commands.command(name="leaderboard", description="View the quiz leaderboard")
    async def leaderboard_cmd(self, interaction: discord.Interaction):
        """Show quiz leaderboard"""
        if not self.leaderboard:
            await interaction.response.send_message("📊 No scores yet! Be the first to play!", ephemeral=True)
            return
        
        # Sort by high score
        sorted_scores = sorted(
            self.leaderboard.items(),
            key=lambda x: x[1]['high_score'],
            reverse=True
        )[:10]  # Top 10
        
        embed = discord.Embed(
            title="🏆 Quiz Leaderboard",
            description="Top 10 Players",
            color=discord.Color.gold()
        )
        
        medals = ["🥇", "🥈", "🥉"]
        
        for i, (user_id, data) in enumerate(sorted_scores):
            medal = medals[i] if i < 3 else f"{i+1}."
            embed.add_field(
                name=f"{medal} {data['username']}",
                value=f"High Score: {data['high_score']} | Games: {data['games_played']}",
                inline=False
            )
        
        await interaction.response.send_message(embed=embed)
    
    @app_commands.command(name="quizstop", description="Stop your current quiz game")
    async def quiz_stop(self, interaction: discord.Interaction):
        """Stop the current quiz"""
        user_id = interaction.user.id
        
        if user_id not in self.active_games:
            await interaction.response.send_message("❌ You don't have an active quiz!", ephemeral=True)
            return
        
        game = self.active_games[user_id]
        del self.active_games[user_id]
        
        await interaction.response.send_message(
            f"🛑 Quiz stopped! Your score was: {game.score} points.",
            ephemeral=True
        )

async def setup(bot):
    await bot.add_cog(Quiz(bot))
