using UnityEngine;
using UnityEngine.UI;
using System.Collections.Generic;

public class ElectricalSafetyIntroSequence : MonoBehaviour
{
    // Assign these in the Inspector (order: CUT_001 .. CUT_006)
    public InstructionCardData[] cuts;
    private InstructionCardView cardView;
    private int currentIndex = 0;

    void Awake()
    {
        // Find the InstructionCardView instance in the scene
        var go = GameObject.Find("InstructionCardView");
        if (go != null) cardView = go.GetComponent<InstructionCardView>();
    }

    void Start()
    {
        if (cardView == null) {
            Debug.LogError("InstructionCardView not found in scene.");
            return;
        }
        if (cuts == null || cuts.Length == 0) {
            Debug.LogError("No cuts assigned to ElectricalSafetyIntroSequence.");
            return;
        }
        // Show first cut
        ShowCurrentCut();
    }

    void ShowCurrentCut()
    {
        var data = cuts[currentIndex];
        // Register button callback
        cardView.Setup(data, OnButtonClicked);
        // TODO: trigger narration audio here using NarrationAudio manager
    }

    void OnButtonClicked(string label)
    {
        // Determine next state based on current cut and button label
        switch (currentIndex)
        {
            case 0: // CUT_001
                if (label == "NEXT") currentIndex = 1; // go to CUT_002
                else if (label == "SKIP") { EndModule(); return; }
                break;
            case 1: // CUT_002
                if (label == "START LESSON") currentIndex = 2; // CUT_003
                break;
            case 2: // CUT_003
            case 3: // CUT_004
            case 4: // CUT_005
                if (label == "UNDERSTAND") currentIndex++;
                break;
            case 5: // CUT_006
                if (label == "UNDERSTAND") { CompletePage1(); return; }
                break;
        }
        // Clamp index
        currentIndex = Mathf.Clamp(currentIndex, 0, cuts.Length - 1);
        ShowCurrentCut();
    }

    void EndModule()
    {
        Debug.Log("CUT_001 SKIP pressed – ending module or jumping to practical labs.");
        // Implement transition to next scene or module as needed.
    }

    void CompletePage1()
    {
        Debug.Log("Page 1 flow completed – proceed to next page or end of training.");
        // Implement transition to next page (Page 2) when ready.
    }
}
