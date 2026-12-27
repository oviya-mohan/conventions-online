from otree.api import *
from random import randint
import numpy as np
import uuid


doc = """
CCL
"""

################################################################################
#CONSTANTS
#define constants used throught this app
#change num_rounds to the required number of rounds - must be a multiple of 21 for 7 colors, 10 for 5 colors
class Constants(BaseConstants):
    name_in_url = 'I_OT_O'
    players_per_group = 2
    #num_rounds = 300 
    num_rounds = 294
    # for test runthroughs
    # num_rounds = 21

#add waiting page for "Room"
# class RoomWaitPage(Page):
#     pass

#add waiting page where grouping happens
class GroupWaitPage(WaitPage):
    template_name = 'I_OT_O/GroupWaitPage.html'
    group_by_arrival_time = True
    
    @staticmethod
    def is_displayed(player):
        # Only show this page in round 1 for initial grouping
        return player.round_number == 1
    
    @staticmethod
    def after_all_players_arrive(group):
        import random
        condition = group.session.config.get('asymmetric_condition', 'with_inst_no_player')
        if condition == 'no_inst_no_player':
            types = ['no_player', 'no_inst']
        elif condition == 'with_inst_no_inst':
            types = ['with_inst', 'no_inst']
        else:
            types = ['no_player', 'with_inst']
        random.shuffle(types)
        for player, inst_type in zip(group.get_players(), types):
            player.participant.vars['instruction_type'] = inst_type

################################################################################
#CREATING SESSIONS
class Subsession(BaseSubsession):
    pass

#creating_session function creates a matrix of stimuli to be used in
#all rounds from colors defined in colors
def creating_session(subsession: Subsession):
    if subsession.round_number == 1:
        session = subsession.session
        #all 21 possible combinations of the 7 colors
        combinations = [[1, 2], [1, 3], [1, 4], [1, 5], [1, 6], [1, 7], [2, 3],
        [2, 4], [2, 5], [2, 6], [2, 7], [3, 4], [3, 5], [3, 6], [3, 7], [4, 5],
        [4, 6], [4, 7], [5, 6], [5, 7], [6, 7]]

        #all 10 possible combinations of 5 colors, exclusing tan(2) and dark blue(3)
        # combinations = [ [1, 4], [1, 5], [1, 6], [1, 7], [4, 5],
        # [4, 6], [4, 7], [5, 6], [5, 7], [6, 7]]

        #creates a matrix of matrices with randomized order of the above
        #combinations for all rounds in the session (defined by num_rounds)
        #each set of 21/10 rounds has all possible combinations
        matrices = []
        for i in range(0, int(Constants.num_rounds/21)):
        # for i in range(0, int(Constants.num_rounds/10)):
            np.random.shuffle(combinations)
            for j in range(0, len(combinations)):
                matrices.append(list(combinations[j]))

        #for participant 1 - randomizing postion of two colored stimuli
        color_1_list_1, color_2_list_1 = [], []
        for i in range(0, Constants.num_rounds):
            color_1 = randint(0, 1)
            if color_1 == 0:
                color_2 = 1
            else:
                color_2 = 0
            color_1_list_1.append(color_1)
            color_2_list_1.append(color_2)

        #for participant 2 - randomizing postion of two colored stimuli
        color_1_list_2, color_2_list_2 = [], []
        for i in range(0, Constants.num_rounds):
            color_1 = randint(0, 1)
            if color_1 == 0:
                color_2 = 1
            else:
                color_2 = 0
            color_1_list_2.append(color_1)
            color_2_list_2.append(color_2)

        session.vars['matrices'] = matrices
        session.vars['color_1_list_1'] = color_1_list_1
        session.vars['color_2_list_1'] = color_2_list_1
        session.vars['color_1_list_2'] = color_1_list_2
        session.vars['color_2_list_2'] = color_2_list_2

################################################################################
#DEFINING GROUPS AND PLAYERS
class Group(BaseGroup):
    pass

#all inputs recieved from the participant throught the app is
#define here under class Player
class Player(BasePlayer):
############################ ONLY FOR FIRST APP ################################
    # name = models.StringField(label = "Name: ")
    age = models.IntegerField(label = "Age: ")
    sex = models.StringField(label = "Sex: ")
    # email = models.StringField(label = "Email: ")
    completion_code = models.StringField()
################################################################################
    answered_time = models.IntegerField()
    response = models.IntegerField()
    
    Q = models.LongStringField(
        label = "Describe the strategy you used to solve the task. Be as detailed as possible. (max. 50 words, please do not use AI generated responses)"
    )
    Q_1 = models.LongStringField(
        label = "How would you explain the best way to solve this task to someone who is about to do it for the first time? (max. 50 words, please do not use AI generated responses)"
    )
    

################################################################################
#FUNCTIONS

#set payoffs calculates the players' payoff at the end of each round
def set_payoffs(group):
    p1 = group.get_player_by_id(1)
    p2 = group.get_player_by_id(2)
    color_1_list_1 = group.session.vars['color_1_list_1']
    color_1_list_2 = group.session.vars['color_1_list_2']

    #for when colors are presented in the same orientation for both players
    #set payoff to 10 when both reposnses are the same
    if color_1_list_1[p1.round_number-1] == color_1_list_2[p2.round_number-1]:
        if p1.response == p2.response:
            p1.payoff = 1
            p2.payoff = 1
        else:
            p1.payoff = 0
            p2.payoff = 0
    #for when colors are NOT presented in the same orientation for both players
    #set payoff to 10 when both reposnses are NOT the same
    else:
        if p1.response == p2.response:
            p1.payoff = 0
            p2.payoff = 0
        else:
            p1.payoff = 1
            p2.payoff = 1

################################################################################
#PAGES
############################ ONLY FOR FIRST APP ################################

def already_participated(label):
    from otree.models import Participant
    return Participant.objects.filter(label=label).exists()

class RepeatParticipant(Page):
    @staticmethod
    def is_displayed(player):
        label = player.participant.label
        return label and already_participated(label)

    @staticmethod
    def vars_for_template(player):
        return dict(worker_id=player.participant.label)

#Info - first page to be displayed for the session - get players' name
class Info(Page):
    form_model='player'
    form_fields = [ 'age', 'sex']
    # form_fields = ['name']
    
    @staticmethod
    def is_displayed(player):
        if player.round_number != 1:
            return False
        label = player.participant.label
        if label and already_participated(label):
            # participant already exists in DB
            return False
        return True
################################################################################

###############################################################################
#Consent form for Prolific

class Consent(Page):
    @staticmethod
    def is_displayed(player):
        return player.round_number == 1
    

#Instructions - displsyed at the beggining of the app
class Instructions_with_inst(Page):
    @staticmethod
    def is_displayed(player):
        return (
            player.round_number == 1
            and player.participant.vars.get('instruction_type') == 'with_inst'
        )
    
class Instructions_no_inst(Page):
    @staticmethod
    def is_displayed(player):
        return (
            player.round_number == 1
            and player.participant.vars.get('instruction_type') == 'no_inst'
        )
    
class Instructions_no_player(Page):
    @staticmethod
    def is_displayed(player):
        return (
            player.round_number == 1
            and player.participant.vars.get('instruction_type') == 'no_player'
        )

#Make_Choice - participants are presented with the two stimuli
#they can make the choice by clicking on either one of the stimuli
#response and reaction time are recorded via HTML and JS in Make_Choice.html
class Make_Choice(Page):

    form_model = 'player'
    form_fields = ['response', 'answered_time']

    #sent to the HTML page Make_Choice.html to display appropriate stimuli
    #(stimuli_1 appears on the left and simutli_2 on the right)
    #position randomization of color is taken care of in creating_session
    @staticmethod
    def vars_for_template(player):
        matrices = player.session.vars['matrices']
        color_1_list_1 = player.session.vars['color_1_list_1']
        color_2_list_1 = player.session.vars['color_2_list_1']
        color_1_list_2 = player.session.vars['color_1_list_2']
        color_2_list_2 = player.session.vars['color_2_list_2']
        if player.id_in_group == 1:
            return dict(
                stimuli_1 = 'images/{}.png'.format(matrices[player.round_number-1]
                [color_1_list_1[player.round_number-1]]),
                stimuli_2 = 'images/{}.png'.format(matrices[player.round_number-1]
                [color_2_list_1[player.round_number-1]]))
        else:
            return dict(
                stimuli_1 = 'images/{}.png'.format(matrices[player.round_number-1]
                [color_1_list_2[player.round_number-1]]),
                stimuli_2 = 'images/{}.png'.format(matrices[player.round_number-1]
                [color_2_list_2[player.round_number-1]]))


#Show_Choice - to highlight the chosen stimuli
#Chosen stimuli blinks a few time while the other stimuli disappears
class Show_Choice(Page):
    #change to adjust how long the blinking stimuli stay on the screen
    timeout_seconds = 0.8

    #sending to the HTML page Show_Choice.html to display chosen stimuli
    #black.png is used to "cover" the stimuli that was not chosen
    @staticmethod
    def vars_for_template(player):
        matrices = player.session.vars['matrices']
        color_1_list_1 = player.session.vars['color_1_list_1']
        color_2_list_1 = player.session.vars['color_2_list_1']
        color_1_list_2 = player.session.vars['color_1_list_2']
        color_2_list_2 = player.session.vars['color_2_list_2']
        if player.id_in_group == 1:
            if player.response == 1:
                return dict(
                    stimuli_1 = 'images/{}.png'.format(matrices[player.round_number-1]
                    [color_1_list_1[player.round_number-1]]),
                    stimuli_2 = 'images/black.png')
            else:
                return dict(
                    stimuli_1 = 'images/black.png',
                    stimuli_2 = 'images/{}.png'.format(matrices[player.round_number-1]
                    [color_2_list_1[player.round_number-1]]))
        else:
            if player.response == 1:
                return dict(
                    stimuli_1 = 'images/{}.png'.format(matrices[player.round_number-1]
                    [color_1_list_2[player.round_number-1]]),
                    stimuli_2 = 'images/black.png')
            else:
                return dict(
                    stimuli_1 = 'images/black.png',
                    stimuli_2 = 'images/{}.png'.format(matrices[player.round_number-1]
                    [color_2_list_2[player.round_number-1]]))

#Results_Correct - page to display reward when both players choose the same
#stimuli - reward in presented in green text
class Results_Correct(Page):
     @staticmethod
     def is_displayed(player):
         return player.payoff == 1
############################ ONLY FOR SECOND APP ###############################
     def vars_for_template(player):
        #Calucuate participant.payoff for second session by subtracting
        #first_total from participant.payoff
        return dict(current_total = player.participant.payoff)
################################################################################

#Red_Flash - screen flashes red when players do NOT choose the same color
class Red_Flash(Page):
    #duration of red flash
     timeout_seconds = 0.3

     @staticmethod
     def is_displayed(player):
         return player.payoff == 0

#Results_Wrong - page to display reward when both players do NOT choose the same
#stimuli - reward in presented in red text
class Results_Wrong(Page):
     @staticmethod
     def is_displayed(player):
         return player.payoff == 0
############################ ONLY FOR SECOND APP ###############################
     def vars_for_template(player):
       #Calucuate participant.payoff for second session by subtracting
       #first_total from participant.payoff
        return dict( current_total = player.participant.payoff)
################################################################################

class WaitForPlayer(WaitPage):
    title_text = "Loading next round... \n Do not switch tabs or leave this page."
    body_text = " "
    pass

class WaitForPlayerResults(WaitPage):
    title_text = "Processing choice..."
    body_text = " "
    pass

#calculates payoff via set_payoff function once both
#players have made thier choice
class ResultsWaitPage(WaitPage):
    title_text = "Processing choice..."
    body_text = " "
    after_all_players_arrive = set_payoffs

#break page that only gets executed on certain round numbers
#can be decided based on how the total number of rounds are to be divided
#currently, breaks at one-third and two-thirds of the total numer of rounds
class Break(Page):
    @staticmethod
    def is_displayed(player):
        return (player.round_number == Constants.num_rounds/3 or
        player.round_number == 2*Constants.num_rounds/3)

#displayed only when all rounds are completed with
#final payoff calculations for the app
class Final_Results(Page):
    @staticmethod
    def is_displayed(player):
        return player.round_number == Constants.num_rounds
############################ ONLY FOR SECOND APP ###############################
    def vars_for_template(player):
      #Calucuate participant.payoff for second session by subtracting
      #first_total from participant.payoff
       return dict(current_total = player.participant.payoff)
################################################################################

#page with questions - defined in Constants
class Questions(Page):
    form_model = 'player'
    form_fields = ['Q']
    @staticmethod
    def is_displayed(player):
        return player.round_number == Constants.num_rounds
    
class Questions_1(Page):
    form_model = 'player'
    form_fields = ['Q_1']
    @staticmethod
    def is_displayed(player):
        return player.round_number == Constants.num_rounds

#Final page of app - use "Advance Slowest Users" after this to move to next app
class Thanks(Page):
    @staticmethod
    def is_displayed(player):
        # Your existing logic to only show this page on the last round
        return player.round_number == Constants.num_rounds

    @staticmethod
    def vars_for_template(player: Player):
        # Use participant.code as the completion code
        return {
            'completion_code': player.participant.code,
        }

################################################################################
#defining sequences of pages to be presented in the app
# with rooms # need to add FinalResults and Questions

########################### For Prolific ########################################
# with_instructions
#page_sequence = [Consent, GroupWaitPage, Info, Instructions_with_inst, WaitForPlayer, Make_Choice, Show_Choice, ResultsWaitPage, Results_Correct, Red_Flash, Results_Wrong,
#Break, Final_Results, Questions, Questions_1, Thanks]

# with_no_instructions
#page_sequence = [Consent, GroupWaitPage, Info, Instructions_no_inst, WaitForPlayer, Make_Choice, Show_Choice, ResultsWaitPage, Results_Correct, Red_Flash, Results_Wrong,
#Break, Final_Results, Questions, Questions_1, Thanks]

# asymmetric (supports with_inst_no_player and no_inst_no_player via session config)
page_sequence = [GroupWaitPage, Info, Instructions_no_player, Instructions_with_inst, Instructions_no_inst, WaitForPlayer, Make_Choice, Show_Choice, ResultsWaitPage, Results_Correct, Red_Flash, Results_Wrong,
Break, Final_Results, Questions, Questions_1, Thanks]

######################### For MTurk ##########################################
# with_instructions
# page_sequence = [GroupWaitPage, Info, Instructions_with_inst, WaitForPlayer, Make_Choice, Show_Choice, ResultsWaitPage, Results_Correct, Red_Flash, Results_Wrong,
# Break, Final_Results, Questions, Questions_1, Thanks]

# with_no_instructions
# page_sequence = [GroupWaitPage, Info, Instructions_no_inst, WaitForPlayer, Make_Choice, Show_Choice, ResultsWaitPage, Results_Correct, Red_Flash, Results_Wrong,
# Break, Final_Results, Questions, Questions_1, Thanks]

# with_no_player
# page_sequence = [GroupWaitPage, Info, Instructions_no_player, WaitForPlayer, Make_Choice, Show_Choice, ResultsWaitPage, Results_Correct, Red_Flash, Results_Wrong,
# Break, Final_Results, Questions, Questions_1, Thanks]


# without room
# page_sequence = [Instructions_with_inst, WaitForPlayer, Make_Choice, Show_Choice, WaitForPlayerResults, ResultsWaitPage, Results_Correct, Red_Flash, Results_Wrong,
# Break, Thanks]

# demo_seq
# page_sequence = [GroupWaitPage, Info, demo_instructions, WaitForPlayer, Make_Choice, Show_Choice, WaitForPlayer, ResultsWaitPage, Results_Correct, Red_Flash, Results_Wrong,Thanks]

#for quick testing purposes ONLY - omits initial pages
# page_sequence = [WaitForPlayer, Make_Choice, Show_Choice, WaitForPlayer,
# ResultsWaitPage, Results_Correct, Red_Flash, Results_Wrong, Break,
# Final_Results, Questions, Thanks]

################################################################################
#custom_export function to save customised data from each round in an csv file
#one csv file per app - download from DATA tab after completion of session
#Download, save and RESET DB, either from terimnal or Heroku Bash,
#before running AGAIN - THIS IS A MUST OR SESSION DATA WILL OVERWRITE!!
def custom_export(players):
    #header row #1
    # yield['participant_number', 'participant_code', 'age', 'sex', 'name', 'email']
    yield['participant_number', 'participant_code', 'instruction_type', 'age', 'sex', 'answer', 'answer_1']
    for p in players:
        answer = p.Q
        answer_1 = p.Q_1
        age = p.age
        sex = p.sex
        instruction_type = p.participant.vars.get('instruction_type', '')
        # email = p.email
        #write only for first (name) and last (answer) round
        if p.round_number == 1 or p.round_number == Constants.num_rounds:
            # yield[p.id_in_group, p.participant.code, age, sex, name, email]
            yield[p.id_in_group, p.participant.code, instruction_type, age, sex, answer, answer_1]

    # header row #2
    yield ['session', 'participant_code', 'round_number', 'participant_number',
    'left_stimuli', 'right_stimuli', 'response' , 'loser', 'answered_time',
    'payoff_round', 'total_payoff']

    for p in players:
        participant = p.participant
        session = p.session
        matrices = session.vars['matrices']
        color_1_list_1 = session.vars['color_1_list_1']
        color_2_list_1 = session.vars['color_2_list_1']
        color_1_list_2 = session.vars['color_1_list_2']
        color_2_list_2 = session.vars['color_2_list_2']
        if p.id_in_group == 1 :
            left_stimuli = (matrices[p.round_number-1]
            [color_1_list_1[p.round_number-1]])
            right_stimuli = (matrices[p.round_number-1]
            [color_2_list_1[p.round_number-1]])
        else:
            left_stimuli = (matrices[p.round_number-1]
            [color_1_list_2[p.round_number-1]])
            right_stimuli = (matrices[p.round_number-1]
            [color_2_list_2[p.round_number-1]])
        if p.response == 1:
            response = left_stimuli
            loser = right_stimuli
        else:
            response = right_stimuli
            loser = left_stimuli
        yield [session.code, participant.code, p.round_number, p.id_in_group,
        left_stimuli, right_stimuli, response, loser, p.answered_time, p.payoff,
        participant.payoff]
