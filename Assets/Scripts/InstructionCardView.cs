using UnityEngine;
using UnityEngine.UI;
using TMPro;

public class InstructionCardView : MonoBehaviour
{
    public TextMeshProUGUI title;
    public TextMeshProUGUI tipScript;
    public TextMeshProUGUI dialogueBody;
    public Image imageContainer;
    public GameObject buttonBar;

    void Awake()
    {
        if (title == null) title = GetComponentInChildren<TextMeshProUGUI>(true);
        if (tipScript == null) tipScript = GetComponentInChildren<TextMeshProUGUI>(true);
        if (dialogueBody == null) dialogueBody = GetComponentInChildren<TextMeshProUGUI>(true);
        if (imageContainer == null) imageContainer = GetComponentInChildren<Image>(true);
        if (buttonBar == null) buttonBar = transform.Find("ButtonBar")?.gameObject;
    }

    /// <summary>
    /// Populate the UI with data and wire button callbacks.
    /// </summary>
    /// <param name="data">InstructionCardData asset containing the content.</param>
    /// <param name="onButtonClicked">Callback receiving the label of the button that was pressed.</param>
    public void Setup(InstructionCardData data, System.Action<string> onButtonClicked)
    {
        if (data == null) return;
        // Ensure UI references are assigned (Awake may not have run in edit mode)
        if (title == null) title = transform.Find("Title")?.GetComponent<TextMeshProUGUI>();
        if (tipScript == null) tipScript = transform.Find("TipScript")?.GetComponent<TextMeshProUGUI>();
        if (dialogueBody == null) dialogueBody = transform.Find("DialogueBody")?.GetComponent<TextMeshProUGUI>();
        if (imageContainer == null) imageContainer = transform.Find("ImageContainer")?.GetComponent<Image>();
        if (buttonBar == null) buttonBar = transform.Find("ButtonBar")?.gameObject;

        title.text = data.title ?? "";
        tipScript.text = data.tipScript ?? "";
        dialogueBody.text = data.dialogueBody ?? "";
        imageContainer.sprite = data.illustration;
        // Ensure image visibility only when a sprite is assigned.
        imageContainer.enabled = data.illustration != null;

        var buttonLabels = data.buttonLabels ?? new string[0];
        var buttons = buttonBar.GetComponentsInChildren<Button>(true);
        foreach (var btn in buttons) btn.gameObject.SetActive(false);
        for (int i = 0; i < Mathf.Min(buttonLabels.Length, buttons.Length); i++)
        {
            var btn = buttons[i];
            btn.gameObject.SetActive(true);
            var txt = btn.GetComponentInChildren<TextMeshProUGUI>(true);
            if (txt != null) txt.text = buttonLabels[i];
            btn.onClick.RemoveAllListeners();
            string labelCopy = buttonLabels[i];
            btn.onClick.AddListener(() => onButtonClicked?.Invoke(labelCopy));
        }
    }
}

