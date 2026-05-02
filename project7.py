#!/usr/bin/env python3
"""
Text-Based Adventure Game
A small dungeon crawler with rooms, items, enemies, and a basic inventory system.
All logic in pure Python - no game engine. Map stored as a dictionary.
"""

import random
import time
from typing import Dict, List, Optional, Tuple

class Item:
    def __init__(self, name: str, description: str, item_type: str, value: int = 0):
        self.name = name
        self.description = description
        self.item_type = item_type  # weapon, armor, potion, key, treasure
        self.value = value
    
    def __str__(self):
        return f"{self.name}: {self.description}"

class Enemy:
    def __init__(self, name: str, health: int, attack: int, description: str, loot: Optional[Item] = None):
        self.name = name
        self.max_health = health
        self.health = health
        self.attack = attack
        self.description = description
        self.loot = loot
        self.alive = True
    
    def take_damage(self, damage: int) -> int:
        """Apply damage to enemy and return actual damage dealt."""
        actual_damage = max(0, damage)
        self.health -= actual_damage
        if self.health <= 0:
            self.health = 0
            self.alive = False
        return actual_damage
    
    def is_alive(self) -> bool:
        return self.alive

class Player:
    def __init__(self, name: str):
        self.name = name
        self.max_health = 100
        self.health = 100
        self.attack = 10
        self.defense = 5
        self.inventory = []
        self.equipped_weapon = None
        self.equipped_armor = None
        self.level = 1
        self.experience = 0
        self.gold = 0
    
    def get_total_attack(self) -> int:
        base_attack = self.attack
        if self.equipped_weapon:
            base_attack += self.equipped_weapon.value
        return base_attack
    
    def get_total_defense(self) -> int:
        base_defense = self.defense
        if self.equipped_armor:
            base_defense += self.equipped_armor.value
        return base_defense
    
    def take_damage(self, damage: int) -> int:
        actual_damage = max(0, damage - self.get_total_defense())
        self.health -= actual_damage
        if self.health < 0:
            self.health = 0
        return actual_damage
    
    def heal(self, amount: int) -> None:
        self.health = min(self.max_health, self.health + amount)
    
    def add_experience(self, exp: int) -> None:
        self.experience += exp
        # Level up every 100 exp
        while self.experience >= self.level * 100:
            self.experience -= self.level * 100
            self.level_up()
    
    def level_up(self) -> None:
        self.level += 1
        self.max_health += 20
        self.health = self.max_health
        self.attack += 5
        self.defense += 3
        print(f"\n*** LEVEL UP! You are now level {self.level}! ***")
        print(f"Health increased to {self.max_health}")
        print(f"Attack increased to {self.attack}")
        print(f"Defense increased to {self.defense}")
    
    def add_item(self, item: Item) -> None:
        self.inventory.append(item)
        if item.item_type == "treasure":
            self.gold += item.value
    
    def equip_item(self, item_name: str) -> bool:
        for item in self.inventory:
            if item.name.lower() == item_name.lower():
                if item.item_type == "weapon":
                    if self.equipped_weapon:
                        print(f"Unequipped {self.equipped_weapon.name}")
                    self.equipped_weapon = item
                    print(f"Equipped {item.name}")
                    return True
                elif item.item_type == "armor":
                    if self.equipped_armor:
                        print(f"Unequipped {self.equipped_armor.name}")
                    self.equipped_armor = item
                    print(f"Equipped {item.name}")
                    return True
                else:
                    print(f"{item.name} cannot be equipped.")
                    return False
        print(f"Item '{item_name}' not found in inventory.")
        return False
    
    def use_potion(self, potion_name: str) -> bool:
        for i, item in enumerate(self.inventory):
            if item.name.lower() == potion_name.lower() and item.item_type == "potion":
                self.heal(item.value)
                print(f"Used {item.name}. Healed for {item.value} HP.")
                self.inventory.pop(i)
                return True
        print(f"Potion '{potion_name}' not found in inventory.")
        return False

class Room:
    def __init__(self, name: str, description: str, items: List[Item] = None, 
                 enemy: Optional[Enemy] = None, exits: Dict[str, str] = None):
        self.name = name
        self.description = description
        self.items = items or []
        self.enemy = enemy
        self.exits = exits or {}
        self.visited = False
    
    def describe(self) -> str:
        desc = f"\n{self.name}\n" + "="*len(self.name) + "\n"
        desc += self.description + "\n"
        
        if self.exits:
            exits_str = ", ".join(self.exits.keys())
            desc += f"Exits: {exits_str}\n"
        
        if self.items and not self.visited:
            desc += "\nYou see: " + ", ".join([item.name for item in self.items]) + "\n"
        
        if self.enemy and self.enemy.is_alive():
            desc += f"\nWARNING: {self.enemy.name} is here!\n"
            desc += f"{self.enemy.description}\n"
        
        self.visited = True
        return desc

class Game:
    def __init__(self):
        self.player = None
        self.current_room = None
        self.rooms = {}
        self.game_over = False
        self.victory = False
        self.create_world()
    
    def create_world(self) -> None:
        """Create the game world map."""
        # Create items
        sword = Item("Rusty Sword", "A slightly rusty but functional sword", "weapon", 5)
        bow = Item("Wooden Bow", "A simple bow made of yew wood", "weapon", 7)
        leather_armor = Item("Leather Armor", "Basic leather armor providing decent protection", "armor", 3)
        health_potion = Item("Health Potion", "A red potion that restores 30 HP", "potion", 30)
        big_potion = Item("Big Health Potion", "A large blue potion that restores 50 HP", "potion", 50)
        gold_key = Item("Golden Key", "A shiny golden key", "key", 0)
        treasure_chest = Item("Treasure Chest", "A chest filled with gold coins", "treasure", 100)
        ancient_scroll = Item("Ancient Scroll", "A mysterious scroll with ancient writings", "treasure", 50)
        
        # Create enemies
        goblin = Enemy("Goblin", 30, 8, "A small green creature with sharp teeth and a crude club.", Item("Goblin Ear", "A gruesome trophy", "treasure", 10))
        skeleton = Enemy("Skeleton", 40, 12, "An animated skeleton wielding a rusty sword.", Item("Bone", "A human bone", "treasure", 5))
        orc = Enemy("Orc Warrior", 60, 15, "A large orc warrior in heavy armor.", Item("Orc Axe", "A crude but effective axe", "weapon", 8))
        dragon = Enemy("Red Dragon", 100, 25, "A massive red dragon with scales like rubies and breath of fire.", Item("Dragon Scale", "A rare dragon scale", "treasure", 200))
        
        # Create rooms
        self.rooms["entrance"] = Room(
            "Dungeon Entrance",
            "You stand at the entrance of a dark dungeon. The air is damp and cold. "
            "Stone walls covered in moss stretch into darkness ahead.",
            [health_potion],
            None,
            {"north": "hallway", "east": "armory"}
        )
        
        self.rooms["hallway"] = Room(
            "Long Hallway",
            "A long hallway with torches flickering on the walls. You can hear dripping water "
            "and distant echoes. The floor is covered in ancient cobwebs.",
            [ancient_scroll],
            goblin,
            {"south": "entrance", "north": "crossroads", "west": "kitchen"}
        )
        
        self.rooms["armory"] = Room(
            "Armory",
            "The armory contains rusted weapons and broken armor racks. A single well-maintained "
            "sword hangs on the wall, gleaming in the torchlight.",
            [sword, leather_armor],
            None,
            {"west": "entrance", "north": "guard_room"}
        )
        
        self.rooms["kitchen"] = Room(
            "Abandoned Kitchen",
            "An old kitchen with a large stone fireplace. Pots and pans lie scattered about. "
            "Something smells rotten in the corner.",
            [big_potion],
            skeleton,
            {"east": "hallway"}
        )
        
        self.rooms["crossroads"] = Room(
            "Crossroads",
            "The hallway opens into a large circular chamber with passages leading in multiple "
            "directions. Ancient runes are carved into the stone floor.",
            [],
            None,
            {"south": "hallway", "east": "library", "west": "treasury", "north": "boss_chamber"}
        )
        
        self.rooms["library"] = Room(
            "Ancient Library",
            "Towering bookshelves line the walls, filled with dusty tomes. A large desk sits "
            "in the center, covered in scrolls and strange instruments.",
            [bow, health_potion],
            None,
            {"west": "crossroads"}
        )
        
        self.rooms["treasury"] = Room(
            "Treasury",
            "This room is filled with gold coins and jewels scattered across the floor. "
            "A massive iron door stands to the north, locked with a golden padlock.",
            [treasure_chest],
            orc,
            {"east": "crossroads"}
        )
        
        self.rooms["guard_room"] = Room(
            "Guard Room",
            "A room where guards once rested. Bunk beds line the walls and weapon racks "
            "stand empty. A golden key glints on a table.",
            [gold_key],
            None,
            {"south": "armory", "east": "crossroads"}
        )
        
        self.rooms["boss_chamber"] = Room(
            "Dragon's Lair",
            "A massive cavern with a high ceiling. Piles of gold and treasures are scattered "
            "around. In the center, a huge red dragon sleeps on a bed of coins.",
            [],
            dragon,
            {"south": "crossroads"}
        )
    
    def start_game(self) -> None:
        """Start a new game."""
        print("=" * 60)
        print("DUNGEON CRAWLER - Text Adventure Game")
        print("=" * 60)
        print("You are a brave adventurer entering the mysterious dungeon.")
        print("Your goal: Find the treasure and defeat the dragon!")
        print("-" * 60)
        
        name = input("Enter your name: ").strip()
        if not name:
            name = "Adventurer"
        
        self.player = Player(name)
        self.current_room = self.rooms["entrance"]
        self.game_over = False
        self.victory = False
        
        print(f"\nWelcome, {self.player.name}!")
        print("Type 'help' for commands list.")
        time.sleep(2)
        
        self.game_loop()
    
    def game_loop(self) -> None:
        """Main game loop."""
        while not self.game_over:
            self.display_status()
            self.display_room()
            self.get_command()
        
        if self.victory:
            print("\n*** VICTORY! ***")
            print("You have conquered the dungeon and claimed its treasures!")
            print(f"Final level: {self.player.level}")
            print(f"Gold collected: {self.player.gold}")
        else:
            print("\n*** GAME OVER ***")
            print("Your adventure ends here...")
    
    def display_status(self) -> None:
        """Display player status."""
        print(f"\n{self.player.name} - Level {self.player.level} Warrior")
        print(f"HP: {self.player.health}/{self.player.max_health}")
        print(f"ATK: {self.player.get_total_attack()} | DEF: {self.player.get_total_defense()}")
        print(f"Gold: {self.player.gold} | EXP: {self.player.experience}")
        
        if self.player.equipped_weapon:
            print(f"Weapon: {self.player.equipped_weapon.name}")
        if self.player.equipped_armor:
            print(f"Armor: {self.player.equipped_armor.name}")
    
    def display_room(self) -> None:
        """Display current room description."""
        print(self.current_room.describe())
    
    def get_command(self) -> None:
        """Get and process player command."""
        command = input("\n> ").strip().lower()
        
        if not command:
            return
        
        parts = command.split()
        action = parts[0]
        target = " ".join(parts[1:]) if len(parts) > 1 else ""
        
        if action in ["go", "move", "walk"]:
            self.move(target)
        elif action in ["look", "examine"]:
            self.look(target)
        elif action in ["take", "get", "grab"]:
            self.take(target)
        elif action in ["inventory", "inv", "i"]:
            self.show_inventory()
        elif action in ["equip", "wear", "wield"]:
            self.equip(target)
        elif action in ["use", "drink"]:
            self.use(target)
        elif action in ["attack", "fight", "hit"]:
            self.attack()
        elif action in ["help", "?"]:
            self.show_help()
        elif action in ["quit", "exit"]:
            self.quit_game()
        else:
            print("Unknown command. Type 'help' for commands.")
    
    def move(self, direction: str) -> None:
        """Move to another room."""
        if direction not in self.current_room.exits:
            print(f"You cannot go {direction}.")
            return
        
        next_room_name = self.current_room.exits[direction]
        
        # Check for locked doors
        if next_room_name == "boss_chamber":
            if not any(item.name == "Golden Key" for item in self.player.inventory):
                print("The door is locked! You need a golden key.")
                return
            else:
                print("You use the golden key to unlock the door.")
        
        self.current_room = self.rooms[next_room_name]
        print(f"You move {direction}.")
    
    def look(self, target: str) -> None:
        """Look at something."""
        if not target:
            print(self.current_room.describe())
            return
        
        # Look at items in room
        for item in self.current_room.items:
            if item.name.lower() == target.lower():
                print(f"{item.description}")
                return
        
        # Look at enemy
        if self.current_room.enemy and self.current_room.enemy.is_alive():
            if self.current_room.enemy.name.lower() == target.lower():
                enemy = self.current_room.enemy
                print(f"{enemy.description}")
                print(f"Health: {enemy.health}/{enemy.max_health}")
                print(f"Attack: {enemy.attack}")
                return
        
        print(f"You don't see a '{target}' here.")
    
    def take(self, item_name: str) -> None:
        """Take an item."""
        if not item_name:
            print("Take what?")
            return
        
        for i, item in enumerate(self.current_room.items):
            if item.name.lower() == item_name.lower():
                self.player.add_item(item)
                self.current_room.items.pop(i)
                print(f"You took the {item.name}.")
                return
        
        print(f"There is no '{item_name}' here.")
    
    def show_inventory(self) -> None:
        """Show player inventory."""
        print("\nInventory:")
        print("-" * 20)
        
        if not self.player.inventory:
            print("Empty")
            return
        
        for item in self.player.inventory:
            print(f"- {item.name} ({item.item_type})")
            if item.item_type == "potion" or item.item_type == "weapon" or item.item_type == "armor":
                print(f"  {item.description}")
    
    def equip(self, item_name: str) -> None:
        """Equip an item."""
        if not item_name:
            print("Equip what?")
            return
        
        self.player.equip_item(item_name)
    
    def use(self, item_name: str) -> None:
        """Use an item."""
        if not item_name:
            print("Use what?")
            return
        
        self.player.use_potion(item_name)
    
    def attack(self) -> None:
        """Attack enemy in current room."""
        if not self.current_room.enemy or not self.current_room.enemy.is_alive():
            print("There is nothing to attack here.")
            return
        
        enemy = self.current_room.enemy
        player_damage = random.randint(self.player.get_total_attack() - 2, self.player.get_total_attack() + 2)
        actual_damage = enemy.take_damage(player_damage)
        
        print(f"You attack {enemy.name} for {actual_damage} damage!")
        
        if not enemy.is_alive():
            print(f"You defeated {enemy.name}!")
            self.player.add_experience(20)
            
            if enemy.loot:
                self.current_room.items.append(enemy.loot)
                print(f"{enemy.name} dropped {enemy.loot.name}!")
            
            # Check for victory
            if enemy.name == "Red Dragon":
                self.victory = True
                self.game_over = True
        else:
            # Enemy counter-attack
            enemy_damage = random.randint(enemy.attack - 2, enemy.attack + 2)
            actual_damage = self.player.take_damage(enemy_damage)
            print(f"{enemy.name} attacks you for {actual_damage} damage!")
            
            if self.player.health <= 0:
                self.game_over = True
    
    def show_help(self) -> None:
        """Show help information."""
        print("\nCommands:")
        print("-" * 20)
        print("go/move [direction] - Move in a direction")
        print("look/examine [target] - Look at something")
        print("take/get [item] - Take an item")
        print("inventory/inv - Show inventory")
        print("equip [item] - Equip weapon or armor")
        print("use/drink [potion] - Use a potion")
        print("attack/fight - Attack enemy")
        print("help/? - Show this help")
        print("quit/exit - Quit game")
    
    def quit_game(self) -> None:
        """Quit the game."""
        confirm = input("Are you sure you want to quit? (yes/no): ").strip().lower()
        if confirm == "yes":
            self.game_over = True

def main():
    """Main function."""
    game = Game()
    game.start_game()

if __name__ == "__main__":
    main()
