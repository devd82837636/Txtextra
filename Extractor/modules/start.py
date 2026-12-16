import re
import random
from pyrogram import filters
from Extractor import app
from config import OWNER_ID, SUDO_USERS
from Extractor.core import script
from Extractor.core.func import subscribe, chk_user
from pyrogram.types import CallbackQuery, InlineKeyboardMarkup, InlineKeyboardButton
from Extractor.modules.appex_v2 import appex_v2_txt
from Extractor.modules.classplus import classplus_txt
from Extractor.modules.pw import pw_mobile, pw_token
from Extractor.modules.exampur import exampur_txt
from Extractor.modules.appex_v3 import appex_v3_txt
from Extractor.modules.khan import khan_login
from Extractor.modules.careerwill import career_willl
from Extractor.core.ask import ConversationCancelled
from Extractor.core.logs import log_text
import asyncio
import logging
from config import PREMIUM_REQUIRED

LOGGER = logging.getLogger(__name__)

# ------------------------------------------------------------------------------- #




buttons = InlineKeyboardMarkup([
                [
                  InlineKeyboardButton("ᴍ ᴏ ᴅ ᴇ s", callback_data="modes_"),
                ],[InlineKeyboardButton("Classplus", callback_data="classplus_"),
                ],[InlineKeyboardButton("Khan", callback_data="khan_"),
                  InlineKeyboardButton("Physics Wallah", callback_data="pw_")
                ]])


modes_button = [[
                  InlineKeyboardButton("ᴄᴜsᴛᴏᴍ", callback_data="custom_"),
                  InlineKeyboardButton("ᴍᴀɴᴜᴀʟ", callback_data="manual_"),
                ],[
                  InlineKeyboardButton("𝐁 𝐀 𝐂 𝐊", callback_data="home_")
                ]]


custom_button = [[
                  InlineKeyboardButton("Appex V2", callback_data="v2_"),
                  InlineKeyboardButton("Appex V3", callback_data="v3_"),
                ],[
                  InlineKeyboardButton("𝐁 𝐀 𝐂 𝐊", callback_data="modes_")
                ]]

button1 = [              
                [
                    InlineKeyboardButton("Careerwill", callback_data="careerwilll_"),
                    InlineKeyboardButton("Sahil Sir", callback_data="Sahil_sir"),
                    InlineKeyboardButton("Ashish Sing Lec", callback_data="Ashish_lec"),   
                    InlineKeyboardButton("Acharya Classes", callback_data="acharya_classes"),
                ],
                [
                    InlineKeyboardButton("Aman Sir", callback_data="aman_sir"),   
                    InlineKeyboardButton("Army Study", callback_data="army_study"),     
                ],
                [
                    InlineKeyboardButton("App Exampur", callback_data="app_exampur"),   
                    InlineKeyboardButton("Anil Sir iti", callback_data="anilsir_iti"),              
                ],
                [
                    InlineKeyboardButton("Achievers Academy", callback_data="achievers_acc"),   
                      InlineKeyboardButton("RG Vikramjeet", callback_data="rg_vikramjeet"),               
                ],
                [
                      
                    InlineKeyboardButton("Cammando Academy", callback_data="commando_acc"),                    
                ],
                [
                    InlineKeyboardButton("Dhananjay IAS", callback_data="dhananjay_ias"),   
                    InlineKeyboardButton("E1 Coaching", callback_data="e1_coaching"),          
                ],
                [
                    InlineKeyboardButton("﹤", callback_data="next_4"),
                    InlineKeyboardButton("ʙ ᴀ ᴄ ᴋ", callback_data="modes_"),
                    InlineKeyboardButton("﹥", callback_data="next_1")
                ]
                ]


button2 = [
                [
                    InlineKeyboardButton("Exampur", callback_data="exampur_"),   
                    InlineKeyboardButton("Education Adda", callback_data="education_adda"),
                ],
                [
                    InlineKeyboardButton("Goal Yaan", callback_data="goal_yaan"),   
                    InlineKeyboardButton("Grow Academy", callback_data="grow_acc"),
                ],
                [
                    InlineKeyboardButton("Gk Cafe", callback_data="gk_cafe"),   
                    InlineKeyboardButton("Gyan Bindu", callback_data="gyan_bindu"),     
                ],
                [
                    
                    InlineKeyboardButton("Mg Concept", callback_data="mg_concept"),              
                ],
                [
                    InlineKeyboardButton("Md Classes", callback_data="md_classes"),   
                    InlineKeyboardButton("Nimisha Bansal", callback_data="nimisha_bansal"),      
                ],
                [
                    InlineKeyboardButton("Note Book", callback_data="note_book"),   
                    InlineKeyboardButton("Nirman IAS", callback_data="nirman_ias"),       
                ],
                [
                    InlineKeyboardButton("﹤", callback_data="manual_"),
                    InlineKeyboardButton("ʙ ᴀ ᴄ ᴋ", callback_data="modes_"),
                    InlineKeyboardButton("﹥", callback_data="next_2")
                ]
                ]



button3 = [              
                [   
                    InlineKeyboardButton("Neo Spark", callback_data="neo_spark"),
                    InlineKeyboardButton("Ng Learners", callback_data="ng_learners"),
                ],
                [   
                    InlineKeyboardButton("Neet Kakajee", callback_data="neet_kakajee"),
                    InlineKeyboardButton("Officers Academy", callback_data="officers_acc"),
                ],
                [
                    InlineKeyboardButton("Ocean Gurukul", callback_data="ocean_gurukul"),
                    InlineKeyboardButton("Perfect Academy", callback_data="perfect_acc")
                ],
                [   
                    InlineKeyboardButton("Parmar Ssc", callback_data="permar_ssc"),
                    
                ],
                [
                    
                    InlineKeyboardButton("Rk Sir", callback_data="rk_sir"),
                ],
                [              
                    InlineKeyboardButton("Rwa", callback_data="rwa_"),
                    InlineKeyboardButton("Samyak", callback_data="samyak_ras")
                ],
                [
                    InlineKeyboardButton("﹤", callback_data="next_1"),
                    InlineKeyboardButton("ʙ ᴀ ᴄ ᴋ", callback_data="modes_"),
                    InlineKeyboardButton("﹥", callback_data="next_3")
                ]
                ]



button4 = [              
                [   
                    InlineKeyboardButton("Sachin Academy", callback_data="sachin_acc"),
                    InlineKeyboardButton("Space IAS", callback_data="space_ias")
                ],
                [   
                    InlineKeyboardButton("Ssc Gurkul", callback_data="ssc_gurukul"),
                    InlineKeyboardButton("Sankalp", callback_data="sankalp_")
                ],
                [
                    InlineKeyboardButton("Study Mantra", callback_data="study_mantra"),
                    InlineKeyboardButton("Science Fun", callback_data="science_fun")
                ],
                [   
                    InlineKeyboardButton("Ssc Maker", callback_data="ss_maker"),
                    InlineKeyboardButton("Target Plus", callback_data="target_plus")
                ],
                [
                    InlineKeyboardButton("Tutors Adda", callback_data="tutors_adda"),
                    InlineKeyboardButton("Think Ssc", callback_data="think_ssc")
                ],
                [              
                    InlineKeyboardButton("Target Upsc", callback_data="target_upsc"),
                    InlineKeyboardButton("Uc Live", callback_data="uc_live")
                ],
                [
                    InlineKeyboardButton("﹤", callback_data="next_2"),
                    InlineKeyboardButton("ʙ ᴀ ᴄ ᴋ", callback_data="modes_"),
                    InlineKeyboardButton("﹥", callback_data="next_4")
                ]
                ]


button5 = [              
                [   
                    InlineKeyboardButton("Vidya Bihar", callback_data="vidya_bihar"),
                    InlineKeyboardButton("Vj Education", callback_data="vj_education")
                ],
                [   
                    InlineKeyboardButton("Winners", callback_data="winners_"),
                    InlineKeyboardButton("Yodha", callback_data="yodha_")
                ],
                [
                    InlineKeyboardButton("YesOfficer", callback_data="yes_officer")
                ],
                [   
                    InlineKeyboardButton("Soon", callback_data="maintainer_"),
                    InlineKeyboardButton("Soon", callback_data="maintainer_")
                ],
                [
                    InlineKeyboardButton("Soon", callback_data="maintainer_"),
                    InlineKeyboardButton("Soon", callback_data="maintainer_")
                ],
                [              
                    InlineKeyboardButton("Soon", callback_data="maintainer_"),
                    InlineKeyboardButton("Soon", callback_data="maintainer_")
                ],
                [
                    InlineKeyboardButton("﹤", callback_data="next_3"),
                    InlineKeyboardButton("ʙ ᴀ ᴄ ᴋ", callback_data="modes_"),
                    InlineKeyboardButton("﹥", callback_data="manual_")
                ]
                ]




back_button  = [[
                    InlineKeyboardButton("ʙᴀᴄᴋ", callback_data="modes_"),                    
                ]]



# ------------------------------------------------------------------------------- #




@app.on_message(filters.command("start"))
async def start(_,message):
  join = await subscribe(_,message)
  if join ==1:
    return
  await message.reply_photo(photo=random.choice(script.IMG), 
                            caption=script.START_TXT.format(message.from_user.mention),
                            reply_markup=buttons)








# callback_data -> (appx version, api host, display name)
APPX_APPS = {
    "ss_maker": ("v3", "sscmakerexampreparationapi.classx.co.in", "SSC Makers"),
    "perfect_acc": ("v3", "perfectionacademyapi.appx.co.in", "Perfection Academy"),
    "e1_coaching": ("v3", "e1coachingcenterapi.classx.co.in", "e1 coaching"),
    "samyak_ras": ("v3", "samyakapi.classx.co.in", "Samyak"),
    "vj_education": ("v3", "vjeducationapi.appx.co.in", "VJ Education"),
    "gyan_bindu": ("v3", "gyanbinduapi.appx.co.in", "Gyan Bindu"),
    "dhananjay_ias": ("v3", "dhananjayiasacademyapi.classx.co.in", "Dhananjay IAS"),
    "think_ssc": ("v3", "thinksscapi.classx.co.in", "Think SSC"),
    "Sahil_sir": ("v2", "quicktrickssahilsirapi.classx.co.in", "Sahil Sir"),
    "Ashish_lec": ("v3", "ashishsinghlecturesapi.classx.co.in", "Ashish Singh"),
    "tutors_adda": ("v3", "tutorsaddaapi.classx.co.in", "Tutors Adda"),
    "nimisha_bansal": ("v3", "nimishabansalapi.appx.co.in", "Nimisha Bansal"),
    "sachin_acc": ("v3", "sachinacademyapi.classx.co.in", "Sachin Academy"),
    "acharya_classes": ("v3", "acharyaclassesapi.classx.co.in", "Acharya Classes"),
    "target_plus": ("v3", "targetpluscoachingapi.classx.co.in", "Target Plus Coaching"),
    "rwa_": ("v3", "rozgarapinew.teachx.in", "Rojgar with Ankit"),
    "winners_": ("v3", "winnersinstituteapi.classx.co.in", "Winners"),
    "ocean_gurukul": ("v3", "oceangurukulsapi.classx.co.in", "Ocean Gurukul"),
    "mg_concept": ("v3", "mgconceptapi.classx.co.in", "MG Concept"),
    "yodha_": ("v3", "yodhaappapi.classx.co.in", "Yodha"),
    "note_book": ("v3", "notebookapi.classx.co.in", "Note Book"),
    "uc_live": ("v2", "ucliveapi.classx.co.in", "UC LIVE"),
    "space_ias": ("v3", "spaceiasapi.classx.co.in", "Space IAS"),
    "rg_vikramjeet": ("v3", "rgvikramjeetapi.akamai.net.in", "RG Vikramjeet"),
    "vidya_bihar": ("v3", "vidyabiharapi.teachx.in", "Vidya Vihar"),
    "aman_sir": ("v2", "amansirenglishapi.classx.co.in", "Aman Sir English"),
    "nirman_ias": ("v3", "nirmaniasapi.classx.co.in", "Nirman IAS"),
    "permar_ssc": ("v3", "parmaracademyapi.classx.co.in", "Parmar Academy"),
    "neo_spark": ("v3", "neosparkapi.classx.co.in", "Neo Spark"),
    "md_classes": ("v3", "mdclassesapi.classx.co.in", "MD Classes"),
    "ng_learners": ("v3", "nglearnersapi.classx.co.in", "NG Learners"),
    "ssc_gurukul": ("v3", "ssggurukulapi.appx.co.in", "SSC Gurukul"),
    "army_study": ("v3", "armystudyliveclassesapi.classx.co.in", "Army Study Live"),
    "sankalp_": ("v3", "sankalpclassesapi.classx.co.in", "Sankalp"),
    "target_upsc": ("v3", "targetupscapi.classx.co.in", "Target UPSC"),
    "gk_cafe": ("v3", "gkcafeapi.classx.co.in", "GK Cafe"),
    "officers_acc": ("v3", "theofficersacademyapi.classx.co.in", "Officers Academy"),
    "rk_sir": ("v3", "rksirofficialapi.classx.co.in", "Rk Sir Official"),
    "study_mantra": ("v3", "studymantraapi.classx.co.in", "Study Mantra"),
    "science_fun": ("v3", "sciencefunapi.classx.co.in", "Science Fun"),
    "grow_acc": ("v3", "growacademyapi.classx.co.in", "Grow Academy"),
    "goal_yaan": ("v3", "goalyaanapi.appx.co.in", "Goal Yaan"),
    "anilsir_iti": ("v3", "anilsiritiapi.classx.co.in", "Anil Sir Iti"),
    "education_adda": ("v3", "educationaddaplusapi.classx.co.in", "Education Adda Plus"),
    "achievers_acc": ("v3", "achieversacademyapi.classx.co.in", "Achievers Academy"),
    "commando_acc": ("v3", "commandoacademyapi.appx.co.in", "Commando Academy"),
    "neet_kakajee": ("v3", "neetkakajeeapi.classx.co.in", "Neet Kaka JEE"),
    "app_exampur": ("v3", "exampurapi.classx.co.in", "App Exampur"),
    "yes_officer": ("v3", "yesofficerapi.classx.co.in", "yes officer"),
}

NAV_CALLBACKS = {"home_", "modes_", "custom_", "manual_", "next_1", "next_2", "next_3", "next_4", "maintainer_", "pw_", "close_data"}


@app.on_callback_query()
async def handle_callback(_, query):
    data = query.data
    try:
        await _dispatch(query, data)
    except ConversationCancelled:
        await query.message.reply_text("Cancelled.")
    except asyncio.TimeoutError:
        await query.message.reply_text("Timed out waiting for your reply. Please start again with /start.")
    except Exception as e:
        LOGGER.exception("callback %s failed", data)
        await query.message.reply_text(f"An error occurred: {e}")


async def _dispatch(query, data):
    nav = {
        "home_": lambda: query.message.edit_text(script.START_TXT.format(query.from_user.mention), reply_markup=buttons),
        "modes_": lambda: query.message.edit_text(script.MODES_TXT, reply_markup=InlineKeyboardMarkup(modes_button)),
        "custom_": lambda: query.message.edit_text(script.CUSTOM_TXT, reply_markup=InlineKeyboardMarkup(custom_button)),
        "manual_": lambda: query.message.edit_text(script.MANUAL_TXT, reply_markup=InlineKeyboardMarkup(button1)),
        "next_1": lambda: query.message.edit_text(script.MANUAL_TXT, reply_markup=InlineKeyboardMarkup(button2)),
        "next_2": lambda: query.message.edit_text(script.MANUAL_TXT, reply_markup=InlineKeyboardMarkup(button3)),
        "next_3": lambda: query.message.edit_text(script.MANUAL_TXT, reply_markup=InlineKeyboardMarkup(button4)),
        "next_4": lambda: query.message.edit_text(script.MANUAL_TXT, reply_markup=InlineKeyboardMarkup(button5)),
    }
    if data in nav:
        return await nav[data]()
    if data == "maintainer_":
        return await query.answer("sᴏᴏɴ.... \n ʙᴏᴛ ᴜɴᴅᴇʀ ɪɴ ᴍᴀɪɴᴛᴀɪɴᴀɴᴄᴇ ", show_alert=True)
    if data == "close_data":
        await query.message.delete()
        if query.message.reply_to_message:
            await query.message.reply_to_message.delete()
        return
    if data == "pw_":
        return await query.message.reply_text(
            "**CHHOSE FROM BELOW **",
            reply_markup=InlineKeyboardMarkup(
                [[InlineKeyboardButton("Mobile No.", callback_data="mobile_"), InlineKeyboardButton("Token", callback_data="token_")]]
            ),
        )

    handlers = {
        "classplus_": lambda: classplus_txt(app, query.message),
        "khan_": lambda: khan_login(app, query.message),
        "careerwilll_": lambda: career_willl(app, query.message),
        "exampur_": lambda: exampur_txt(app, query.message),
        "mobile_": lambda: pw_mobile(app, query.message),
        "token_": lambda: pw_token(app, query.message),
        "v2_": lambda: _custom_appx(query, appex_v2_txt),
        "v3_": lambda: _custom_appx(query, appex_v3_txt),
    }
    for cb, (version, api, name) in APPX_APPS.items():
        fn = appex_v2_txt if version == "v2" else appex_v3_txt
        handlers[cb] = (lambda fn=fn, api=api, name=name: fn(app, query.message, api, name))

    handler = handlers.get(data)
    if handler is None:
        return await query.answer("This option is not available.", show_alert=True)

    if PREMIUM_REQUIRED and await chk_user(query, query.from_user.id):
        return
    await query.answer()
    await log_text(app, f"#extract {data} by {query.from_user.id}")
    await handler()


async def _custom_appx(query, fn):
    reply = await app.ask(
        query.message.chat.id,
        text="**SEND APPX API\n\n✅ Example:\ntcsexamzoneapi.classx.co.in**",
    )
    api_txt = (reply.text or "").strip()
    host = api_txt.replace("https://", "").replace("http://", "").strip("/")
    name = host.split(".")[0].replace("api", "")
    await fn(app, query.message, host, name)
