import { Link } from 'react-router'
import { useDocumentTitle } from '@/shared/hooks/useDocumentTitle'

export function AboutPage() {
  useDocumentTitle('About')
  return (
    <>
      <section className="details-intro">
        <div className="shell intro-content">
          <h1>About OpenScholar</h1>
          <p>Educational opportunities should be accessible to everyone.</p>
        </div>
      </section>
      <article className="shell page-space about-page reading-content">
        <section>
          <h2>Why we built it</h2>
          <p>
            Scholarship and program information is spread across university websites, directories
            and community posts. OpenScholar brings funding, eligibility and deadlines into one
            searchable catalog that anyone can browse without an account.
          </p>
          <p>
            OpenScholar began as a final project for the Introduction to Open Source course at
            Kazakh-British Technical University.
          </p>
        </section>
        <section>
          <h2>Education and inclusion</h2>
          <p>
            The project aims to support SDG target 4.3 on access to tertiary education and target
            10.2 on social inclusion by making opportunities easier to find. We use the Digital
            Public Goods Standard as a self-assessment framework and have no official DPG
            recognition.
          </p>
          <a href="https://www.digitalpublicgoods.net/standard/">Digital Public Goods Standard</a>
        </section>
        <section>
          <h2>Sources and licensing</h2>
          <p>
            Listings show where the information came from. A verified label means a maintainer has
            reviewed the official source. Demo entries illustrate how the catalog works. Application
            decisions and processes belong to the opportunity provider.
          </p>
          <p>
            The application code is MIT licensed. Original demo metadata is dedicated under CC0.
          </p>
          <a href="https://github.com/SamuelStrand/OpenScholar">Project repository</a>
        </section>
        <Link className="back-link" to="/">
          Explore opportunities
        </Link>
      </article>
    </>
  )
}
