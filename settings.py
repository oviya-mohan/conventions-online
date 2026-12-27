from os import environ

SESSION_CONFIGS = [
    dict(
        name= 'KH_KW', #'I_OT',
        display_name = "Collective Cognition Lab",
        app_sequence=['KH_KW'], #['I_OT_O'],
        num_demo_participants=1, #0 for using rooms
        # use_browser_bots = True,
        bot_strategy='KH_MINIMAL',
        bot_max_wait=0
    ),
    dict(
        name='I_OT_O_assymetric',
        display_name="Collective Cognition Lab (Asymmetric Instructions: Inst vs. SS)",
        app_sequence=['consent', 'I_OT_O'],
        num_demo_participants=2, #0 for using rooms
        asymmetric_condition='with_inst_no_player',
    ),
    dict(
        name='I_OT_O_asymmetric_no_inst',
        display_name="Collective Cognition Lab (Asymmetric: No Inst vs SS)",
        app_sequence=['consent', 'I_OT_O'],
        num_demo_participants=2, #0 for using rooms
        asymmetric_condition='no_inst_no_player',
    ),
    dict(
        name='I_OT_O_asymmetric_inst_no_inst',
        display_name="Collective Cognition Lab (Asymmetric: Inst vs No Inst)",
        app_sequence=['consent', 'I_OT_O'],
        num_demo_participants=2, #0 for using rooms
        asymmetric_condition='with_inst_no_inst',
    ),
]

# if you set a property in SESSION_CONFIG_DEFAULTS, it will be inherited by all configs
# in SESSION_CONFIGS, except those that explicitly override it.
# the session config can be accessed from methods in your apps as self.session.config,
# e.g. self.session.config['participation_fee']

SESSION_CONFIG_DEFAULTS =       dict(
    real_world_currency_per_point=1.00,
    participation_fee=0.00,
    doc="",
    mturk_hit_settings=dict(
    keywords='bonus, study',
    title='Title for your experiment',
    description='Description for your experiment',
    frame_height=500,
    template='I_OT_O/mturk_template.html',
    minutes_allotted_per_assignment=60,
    expiration_hours=7 * 24,
    qualification_requirements=[]
    # grant_qualification_id='YOUR_QUALIFICATION_ID_HERE', # to prevent retakes
),
    )

ROOMS = [
    dict(
        name='ccl_room',
        display_name='Collective Cognition Lab',
    ),
]


#defining first_total to pass total payoff in first app to second
#mostly for display purposes for players
PARTICIPANT_FIELDS = ['first_total']
SESSION_FIELDS = []

# ISO-639 code
# for example: de, fr, ja, ko, zh-hans
LANGUAGE_CODE = 'en'

# e.g. EUR, GBP, CNY, JPY
REAL_WORLD_CURRENCY_CODE = 'USD'
USE_POINTS = True

ADMIN_USERNAME = 'admin'
# for security, best to set admin password in an environment variable
ADMIN_PASSWORD = environ.get('OTREE_ADMIN_PASSWORD')

DEMO_PAGE_INTRO_HTML = """ """

POINTS_CUSTOM_NAME = " "

SECRET_KEY = '7610452390128'


