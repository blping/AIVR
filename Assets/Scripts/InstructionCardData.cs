using UnityEngine;

[CreateAssetMenu(fileName = "InstructionCardData", menuName = "UI/Instruction Card Data")]
public class InstructionCardData : ScriptableObject
{
    public string title;
    public string tipScript;
    public string dialogueBody;
    public Sprite illustration;
    public string[] buttonLabels; // e.g. "SKIP", "NEXT"
    // You can add UnityEvent callbacks here if needed.
}