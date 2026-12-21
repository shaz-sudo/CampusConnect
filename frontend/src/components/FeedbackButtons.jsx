import { ThumbsDown, ThumbsUp } from 'lucide-react'
export default function FeedbackButtons({ T, onRate }) {
  return <><button className="btn-ghost" onClick={() => onRate(true)}><ThumbsUp size={13} />{T.helpful}</button>
    <button className="btn-ghost" onClick={() => onRate(false)}><ThumbsDown size={13} />{T.notHelpful}</button></>
}
