# obsidian-workout-log

Open the "demo" folder as a vault in Obsidian and start from "Gym Log". No community plugins are needed.

Forked from BugBoysWorld and would not be possible without his wonderful YouTube tutorial guide. 
Video Link:
https://youtu.be/KXtrzfJ-_IM

I'm relatively new to programming so my formatting sucks, sorry lol.

Core Plugins Required (already turned on in the demo vault):
 - Bases (tables, summaries and charts)
 - Unique note creator (the "Add Exercise" link)
 - Templates

Made for Obsidian 1.16 or newer. The tables and charts also work in 1.12, but new exercise pages start empty there until you run "Exercise Seperator.py".

This Obsidian repository will allow you to track your exercise/training workouts.

Logging a workout
 - click "Add Exercise" in "Gym Log" (or the "Create new unique note" button in the left ribbon) and fill in the properties
 - exercise and type show a drop down list of the values you already use
 - put kilograms in weight, or pounds in weight_lbs. Pounds are converted to kg in every table and chart
 - leave anything you don't need blank
 - the "New" button above a table does not fill in the date, so use "Add Exercise" instead

Adding your own exercises
 - type the new name as a link in the exercise property, e.g. [[Hip Thrust]], then click it. The page is created in "Exercises" with its chart and table
 - paste a video link in the video property of that page, and it shows up next to the exercise in the tables
 - this works because new notes in this vault go to "Exercises" and use "Log/templates/exercise_page.md". You can change that in Settings -> Files and links

Summaries
 - the weekly, monthly, quarterly and annual pages show the current period by exercise, followed by all periods
 - set period_date at the top of a page to any day to look at an older period
 - volume is sets x reps x weight in kg

Exercise Seperator.py
 - optional. It upgrades logs made with the older version of this vault, and creates pages for exercises that don't have one
 - run it from the link at the bottom of "Gym Log". Obsidian asks "Run executable file?" first, then opens it with the default app for .py files, so Python has to be that app
 - to upgrade your own older vault: make a backup, copy over everything in "demo" (including the hidden ".obsidian" folder) except "Log/workouts", then run it. After that you can turn off the old plugins and delete the old exercise pages (their names start with a space)

Idea To-do List
 - ~~automate the autonumber~~ Added HH*mm*ss to file names, effectively preventing duplicates
 - ~~create summary pages for weekly, monthly, quarterly, and annual~~ Added in "Summaries"
 - ~~format/style the dataview tables~~ Added tables for each workout sorted by date, descending(i.e. most recent file is at the top)
 - ~~show previous workout for the same day of the week.~~ Added to "Gym Log", most recent at the top
 - ~~remove the need to add zeros for items that are not used~~ Removed "time" property from exercises. Blank properties now work everywhere
 - ~~link exercise name to a video demostration~~ Exercise names link to their page, which has a video property. The tables also have a Watch link
 - ~~dynamically change the "/Exercise" files?? I doubt that's possible in obsidian.~~ It is, with Bases. Tables update as you log, charts when you open the page
 - ~~execute the python script from obsidian.~~ Link at the bottom of "Gym Log"
 - ~~automatically identify and convert from imperial to metric.~~ Pounds are converted to kg in every table and chart
 - ~~replace community plugins with native features~~ Buttons, Dataview, QuickAdd and Charts are no longer needed
