using UnityEngine;
using UnityEngine.UI;

namespace LessonUI
{
    public class ScreenSwitcher : MonoBehaviour
    {
        // Assign the screen that should be activated when this button is pressed.
        // For the WelcomeScreen, set to the LessonIntroScreen.
        // For the LessonIntroScreen, set to the Cut003Screen.
        // For Tip screens, set to the next Tip screen.
        public GameObject targetScreen;

        void Start()
        {
            // Auto‑wire the button on this screen to call SwitchScreen.
            var button = GetComponentInChildren<Button>();
            if (button != null)
            {
                button.onClick.AddListener(SwitchScreen);
            }
        }

        /// <summary>
        /// Switches from the current screen (the GameObject this component is attached to)
        /// to the assigned target screen.
        /// </summary>
        public void SwitchScreen()
        {
            if (targetScreen == null)
            {
                Debug.LogWarning($"ScreenSwitcher on {gameObject.name} has no targetScreen assigned.");
                return;
            }

            // Deactivate current screen
            gameObject.SetActive(false);
            // Activate the target screen
            targetScreen.SetActive(true);
        }
    }
}
